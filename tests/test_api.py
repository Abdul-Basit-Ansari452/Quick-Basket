"""Offline tests for FastAPI API (no real OpenAI calls)."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from copilot.api import create_app
from copilot.store import Store
from tests.fakes import FakeChatModel


DATA_DIR = "data"
TODAY = "2026-12-21"


def _make_store() -> Store:
    return Store(data_dir=DATA_DIR, today=TODAY)


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_health_endpoint() -> None:
    app = create_app(model=FakeChatModel(responses=["ok"]), store=_make_store())
    client = TestClient(app)

    resp = client.get("/health")

    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_chat_returns_thread_id_and_reply_and_masks_pii(tmp_path: Path) -> None:
    log_path = tmp_path / "api.jsonl"
    model = FakeChatModel(
        responses=[
            {
                "content": "",
                "tool_calls": [
                    {
                        "name": "get_order",
                        "args": {"order_id": "QB-1001"},
                        "id": "call-1",
                        "type": "tool_call",
                    }
                ],
            },
            "Order QB-1001 is delivered. Phone is 0300-1234567.",
        ]
    )
    app = create_app(model=model, store=_make_store(), log_path=str(log_path))
    client = TestClient(app)

    resp = client.post("/chat", json={"message": "Where is order QB-1001?", "thread_id": "thread-1"})

    assert resp.status_code == 200
    body = resp.json()
    assert body["thread_id"] == "thread-1"
    assert isinstance(body["reply"], str)
    assert "QB-1001" in body["reply"]
    # API should not leak raw phone in response
    assert "03001234567" not in body["reply"]
    assert "0300-1234567" not in body["reply"]

    rows = _read_jsonl(log_path)
    assert any(r.get("event") == "message_in" and r.get("thread_id") == "thread-1" for r in rows)
    assert any(r.get("event") == "message_out" and r.get("thread_id") == "thread-1" for r in rows)
    dumped = json.dumps(rows, ensure_ascii=False)
    assert "03001234567" not in dumped


def test_chat_refund_approval_gating(tmp_path: Path) -> None:
    log_path = tmp_path / "api.jsonl"
    store = _make_store()
    model = FakeChatModel(
        responses=[
            {
                "content": "",
                "tool_calls": [
                    {
                        "name": "issue_refund",
                        "args": {"order_id": "QB-1001", "sku": "F-102", "reason": "damaged"},
                        "id": "call-refund-1",
                        "type": "tool_call",
                    }
                ],
            },
            "Refund issued after approval.",
        ]
    )
    app = create_app(model=model, store=store, log_path=str(log_path))
    client = TestClient(app)

    first = client.post(
        "/chat",
        json={"message": "Issue refund for QB-1001 F-102 damaged", "thread_id": "refund-thread"},
    )

    assert first.status_code == 200
    body1 = first.json()
    assert body1["thread_id"] == "refund-thread"
    assert body1["status"] == "needs_approval"
    assert "issue_refund" in json.dumps(body1, ensure_ascii=False)
    assert store.list_refunds() == []

    second = client.post(
        "/chat",
        json={"thread_id": "refund-thread", "decision": "approve"},
    )

    assert second.status_code == 200
    body2 = second.json()
    assert body2["thread_id"] == "refund-thread"
    assert body2["status"] in {"ok", "completed"}
    assert store.list_refunds() == [
        {
            "refund_id": "RF-0001",
            "order_id": "QB-1001",
            "sku": "F-102",
            "reason": "damaged",
            "amount": 520,
        }
    ]


def test_chat_invalid_payload_returns_422() -> None:
    app = create_app(model=FakeChatModel(responses=["ok"]), store=_make_store())
    client = TestClient(app)

    # missing message and no decision -> invalid
    resp = client.post("/chat", json={"thread_id": "t1"})
    assert resp.status_code == 422

    # bad decision value
    resp2 = client.post("/chat", json={"thread_id": "t1", "decision": "maybe"})
    assert resp2.status_code == 422
