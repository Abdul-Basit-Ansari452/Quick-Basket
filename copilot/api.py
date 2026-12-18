"""FastAPI app for QuickBasket Support Copilot."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from langgraph.types import Command
from pydantic import BaseModel, ConfigDict, Field, model_validator

from copilot.agent import build_agent
from copilot.config import get_model, store_today
from copilot.logs import log_event
from copilot.safety import mask_pii
from copilot.store import Store


WEB_DIR = Path(__file__).resolve().parents[1] / "web"


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str | None = None
    thread_id: str | None = None
    decision: Literal["approve", "reject"] | None = None
    reason: str | None = None

    @model_validator(mode="after")
    def _validate_payload(self) -> "ChatRequest":
        has_message = isinstance(self.message, str) and self.message.strip() != ""
        has_decision = self.decision is not None
        if has_message == has_decision:
            # require exactly one of: message OR decision
            raise ValueError("Provide either a non-empty 'message' or a 'decision' (approve/reject).")
        if self.decision is None and self.reason is not None:
            raise ValueError("'reason' is only valid with a decision.")
        return self


class ChatResponse(BaseModel):
    thread_id: str
    reply: str
    status: Literal["ok", "needs_approval", "completed"] = "ok"
    interrupt: dict[str, Any] | None = None


def _new_thread_id() -> str:
    return str(uuid.uuid4())


def _extract_reply(result: dict[str, Any]) -> str:
    messages = result.get("messages", []) if isinstance(result, dict) else []
    if not messages:
        return ""
    last = messages[-1]
    content = getattr(last, "content", "")
    return str(content or "")


def _interrupt_payload(result: dict[str, Any]) -> dict[str, Any] | None:
    interrupts = result.get("__interrupt__")
    if not interrupts:
        return None
    first = interrupts[0] if isinstance(interrupts, (list, tuple)) else interrupts
    value = getattr(first, "value", first)
    if isinstance(value, dict):
        return value
    return {"value": str(value)}


def create_app(
    *,
    model: Any = None,
    store: Store | None = None,
    log_path: str = "logs/copilot.jsonl",
) -> FastAPI:
    """Create FastAPI app. Dependencies can be injected for offline tests."""
    app = FastAPI(title="QuickBasket Support Copilot API")
    app.state.model = model
    app.state.store = store
    app.state.log_path = log_path
    app.state.agents: dict[str, Any] = {}

    def _get_model() -> Any:
        if app.state.model is None:
            app.state.model = get_model()
        return app.state.model

    def _get_store() -> Store:
        if app.state.store is None:
            app.state.store = Store(data_dir="data", today=store_today())
        return app.state.store

    def _get_agent() -> Any:
        # single agent instance backed by per-thread checkpointer state
        agent = app.state.agents.get("main")
        if agent is None:
            agent = build_agent(model=_get_model(), store=_get_store(), log_path=app.state.log_path)
            app.state.agents["main"] = agent
        return agent

    if WEB_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")

        @app.get("/", include_in_schema=False)
        def index() -> FileResponse:
            return FileResponse(WEB_DIR / "index.html")

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/chat", response_model=ChatResponse)
    def chat(req: ChatRequest) -> ChatResponse:
        thread_id = req.thread_id or _new_thread_id()
        config = {"configurable": {"thread_id": thread_id}}
        agent = _get_agent()

        try:
            if req.decision is not None:
                decision: dict[str, Any] = {"type": req.decision}
                if req.reason:
                    decision["message"] = req.reason
                log_event(
                    app.state.log_path,
                    "approval",
                    thread_id=thread_id,
                    tool="issue_refund",
                    decision=req.decision,
                    reason=req.reason or "",
                )
                result = agent.invoke(Command(resume={"decisions": [decision]}), config=config)
            else:
                message = str(req.message or "")
                log_event(app.state.log_path, "message_in", thread_id=thread_id, text=message, chars=len(message))
                result = agent.invoke({"messages": [{"role": "user", "content": message}]}, config=config)
        except Exception as exc:  # noqa: BLE001
            log_event(app.state.log_path, "error", level="ERROR", thread_id=thread_id, where="api.chat", error=str(exc))
            raise HTTPException(status_code=500, detail="Chat processing failed.") from exc

        interrupt = _interrupt_payload(result if isinstance(result, dict) else {})
        if interrupt is not None:
            reply = "Refund approval required before issuing refund."
            safe_reply = mask_pii(reply)
            log_event(app.state.log_path, "message_out", thread_id=thread_id, text=safe_reply)
            return ChatResponse(thread_id=thread_id, reply=safe_reply, status="needs_approval", interrupt=interrupt)

        reply = mask_pii(_extract_reply(result if isinstance(result, dict) else {}))
        log_event(app.state.log_path, "message_out", thread_id=thread_id, text=reply)
        status: Literal["ok", "needs_approval", "completed"] = "completed" if req.decision is not None else "ok"
        return ChatResponse(thread_id=thread_id, reply=reply, status=status)

    return app


app = create_app()
