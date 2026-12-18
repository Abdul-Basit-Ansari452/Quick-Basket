"""CLI entrypoints for QuickBasket Support Copilot (contract)."""

from __future__ import annotations

import argparse
import json
import uuid
from pathlib import Path
from typing import Any, Callable

from copilot.agent import build_agent
from copilot.config import get_model, store_today
from copilot.logs import log_event, summarize_logs
from copilot.store import Store


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="copilot.cli")
    sub = parser.add_subparsers(dest="command", required=True)

    chat = sub.add_parser("chat", help="Run staff chat loop")
    chat.add_argument("--log-path", default="logs/copilot.jsonl")

    logs = sub.add_parser("logs", help="Show log summary or recent lines")
    logs.add_argument("--path", default="logs/copilot.jsonl")
    logs.add_argument("--last", type=int, default=None)

    triage = sub.add_parser("triage", help="Triage a single message (bonus)")
    triage.add_argument("message")

    return parser


def _new_thread_id() -> str:
    return str(uuid.uuid4())


def _print_log_line(row: dict[str, Any], print_fn: Callable[..., Any]) -> None:
    ts = row.get("time", "")
    level = row.get("level", "")
    event = row.get("event", "")
    rest = {k: v for k, v in row.items() if k not in {"time", "level", "event"}}
    print_fn(f"{ts} {level} {event} {json.dumps(rest, ensure_ascii=False)}")


def _run_chat(
    *,
    log_path: str,
    model: Any,
    store: Store,
    input_fn: Callable[[str], str],
    print_fn: Callable[..., Any],
) -> int:
    agent = build_agent(model=model, store=store, log_path=log_path)
    thread_id = _new_thread_id()
    config = {"configurable": {"thread_id": thread_id}}

    print_fn("QuickBasket Support Copilot chat. Type 'new' for a new chat, 'exit' to quit.")
    while True:
        try:
            user_text = input_fn("you> ")
        except EOFError:
            print_fn("")
            return 0
        except KeyboardInterrupt:
            print_fn("")
            return 0

        if user_text is None:
            continue
        stripped = user_text.strip()
        if stripped.lower() == "exit":
            return 0
        if stripped.lower() == "new":
            thread_id = _new_thread_id()
            config = {"configurable": {"thread_id": thread_id}}
            print_fn("New chat started.")
            continue

        log_event(log_path, "message_in", thread_id=thread_id, text=user_text, chars=len(user_text))

        try:
            result = agent.invoke({"messages": [{"role": "user", "content": user_text}]}, config=config)
            messages = result.get("messages", []) if isinstance(result, dict) else []
            reply = ""
            if messages:
                last = messages[-1]
                reply = getattr(last, "content", "") or ""
            reply = str(reply)
        except Exception as exc:  # noqa: BLE001
            log_event(log_path, "error", level="ERROR", thread_id=thread_id, where="chat", error=str(exc))
            reply = "Sorry, something went wrong. I can create a ticket for staff to follow up."

        log_event(log_path, "message_out", thread_id=thread_id, text=reply)
        print_fn(reply)

    # unreachable


def _run_logs(*, path: str, last: int | None, print_fn: Callable[..., Any]) -> int:
    if last is None:
        summary = summarize_logs(path)
        print_fn(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    p = Path(path)
    if not p.exists():
        return 0
    lines = [line for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
    for line in lines[-max(last, 0):]:
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            print_fn(line)
            continue
        _print_log_line(row, print_fn)
    return 0


def main(
    argv: list[str] | None = None,
    *,
    model: Any = None,
    store: Store | None = None,
    input_fn: Callable[[str], str] = input,
    print_fn: Callable[..., Any] = print,
) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "logs":
        return _run_logs(path=args.path, last=args.last, print_fn=print_fn)

    if args.command == "triage":
        try:
            from copilot.triage import triage_message  # type: ignore
        except Exception:
            print_fn("Triage is not implemented.")
            return 1
        mdl = model or get_model()
        result = triage_message(args.message, mdl)
        print_fn(getattr(result, "model_dump_json", lambda: str(result))())
        return 0

    if args.command == "chat":
        mdl = model or get_model()
        st = store or Store(data_dir="data", today=store_today())
        return _run_chat(
            log_path=args.log_path,
            model=mdl,
            store=st,
            input_fn=input_fn,
            print_fn=print_fn,
        )

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
