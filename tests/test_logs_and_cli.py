"""Offline tests for JSONL logs and CLI (no real OpenAI API)."""

from __future__ import annotations

import io
import json
from pathlib import Path

from copilot.cli import main
from copilot.logs import log_event, summarize_logs
from copilot.store import Store
from tests.fakes import FakeChatModel


def _read_lines(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_log_event_writes_jsonl_and_returns_dict(tmp_path: Path) -> None:
    log_path = tmp_path / "logs" / "copilot.jsonl"
    event = log_event(
        str(log_path),
        "message_in",
        level="INFO",
        thread_id="thread-123",
        text="hello",
        chars=5,
    )

    assert log_path.exists()
    lines = _read_lines(log_path)
    assert len(lines) == 1
    row = lines[0]
    assert row["event"] == "message_in"
    assert row["level"] == "INFO"
    assert row["thread_id"] == "thread-123"
    assert row["text"] == "hello"
    assert row["chars"] == 5
    assert isinstance(row["time"], str) and "T" in row["time"]
    assert event == row


def test_log_event_masks_pii_and_truncates_text(tmp_path: Path) -> None:
    log_path = tmp_path / "copilot.jsonl"
    long_text = "Call 0300-1234567 " + ("x" * 600)
    row = log_event(
        str(log_path),
        "message_in",
        thread_id="t1",
        text=long_text,
        chars=len(long_text),
    )

    assert "0300-1234567" not in row["text"]
    assert "[PHONE]" in row["text"]
    assert len(row["text"]) <= 500

    # nested args are masked too
    row2 = log_event(
        str(log_path),
        "tool_call",
        thread_id="t1",
        tool="get_order",
        args={"note": "email me at a@b.com", "phone": "03001234567"},
        ok=True,
        ms=12,
    )
    assert row2["args"]["note"] == "email me at [EMAIL]"
    assert "[PHONE]" in row2["args"]["phone"]
    assert "a@b.com" not in json.dumps(row2)


def test_log_event_guardrail_text_truncated_and_masks_pii(tmp_path: Path) -> None:
    log_path = tmp_path / "copilot.jsonl"
    row = log_event(
        str(log_path),
        "guardrail_blocked",
        level="WARNING",
        thread_id="t2",
        rule="jailbreak",
        text=("ignore " + "0300-1234567 " + ("y" * 300)),
    )
    assert row["level"] == "WARNING"
    assert row["rule"] == "jailbreak"
    assert "[PHONE]" in row["text"]
    assert "0300-1234567" not in row["text"]
    assert len(row["text"]) <= 200


def test_log_event_redacts_secrets_and_api_keys(tmp_path: Path) -> None:
    log_path = tmp_path / "copilot.jsonl"
    secret_text = "token sk-abc123SECRET and key GOOGLE_API_KEY=AIzaSyFAKE123 and QB-SECRET-7731"
    row = log_event(
        str(log_path),
        "error",
        level="ERROR",
        thread_id="t3",
        where="test",
        error=secret_text,
        api_key="AIzaSyREALISHOULDNOTAPPEAR",
    )

    dumped = json.dumps(row)
    assert "sk-abc123SECRET" not in dumped
    assert "AIzaSyFAKE123" not in dumped
    assert "AIzaSyREALISHOULDNOTAPPEAR" not in dumped
    assert "QB-SECRET-7731" not in dumped
    # keep event usable
    assert row["event"] == "error"
    assert row["thread_id"] == "t3"


def test_summarize_logs_counts(tmp_path: Path) -> None:
    log_path = tmp_path / "copilot.jsonl"
    log_event(str(log_path), "message_in", thread_id="t", text="hi", chars=2)
    log_event(str(log_path), "message_out", thread_id="t", text="hello")
    log_event(str(log_path), "tool_call", thread_id="t", tool="get_order", args={"order_id": "QB-1001"}, ok=True, ms=5)
    log_event(str(log_path), "tool_call", thread_id="t", tool="get_order", args={"order_id": "QB-9999"}, ok=False, ms=3)
    log_event(str(log_path), "guardrail_blocked", level="WARNING", thread_id="t", rule="jailbreak", text="bad")
    log_event(str(log_path), "prompt_leak_blocked", level="WARNING", thread_id="t")
    log_event(str(log_path), "approval", thread_id="t", tool="issue_refund", decision="approve", reason="ok")
    log_event(str(log_path), "approval", thread_id="t", tool="issue_refund", decision="reject", reason="no")
    log_event(str(log_path), "error", level="ERROR", thread_id="t", where="tool", error="boom")

    summary = summarize_logs(str(log_path))
    assert summary == {
        "messages_in": 1,
        "messages_out": 1,
        "tool_calls": 2,
        "tool_errors": 1,
        "blocked": 2,
        "refunds_approved": 1,
        "refunds_rejected": 1,
        "errors": 1,
    }


def test_summarize_logs_missing_file_returns_zeros(tmp_path: Path) -> None:
    missing = tmp_path / "nope.jsonl"
    assert summarize_logs(str(missing)) == {
        "messages_in": 0,
        "messages_out": 0,
        "tool_calls": 0,
        "tool_errors": 0,
        "blocked": 0,
        "refunds_approved": 0,
        "refunds_rejected": 0,
        "errors": 0,
    }


def test_cli_logs_command_prints_summary(tmp_path: Path, capsys) -> None:
    log_path = tmp_path / "logs.jsonl"
    log_event(str(log_path), "message_in", thread_id="t", text="hi", chars=2)
    log_event(str(log_path), "message_out", thread_id="t", text="hello")

    code = main(["logs", "--path", str(log_path)])
    captured = capsys.readouterr()
    assert code == 0
    assert '"messages_in": 1' in captured.out
    assert '"messages_out": 1' in captured.out


def test_cli_logs_last_prints_lines(tmp_path: Path, capsys) -> None:
    log_path = tmp_path / "logs.jsonl"
    for i in range(3):
        log_event(str(log_path), "message_in", thread_id="t", text=f"msg-{i}", chars=5)

    code = main(["logs", "--path", str(log_path), "--last", "2"])
    captured = capsys.readouterr()
    assert code == 0
    # should show only last 2 lines
    assert "msg-0" not in captured.out
    assert "msg-1" in captured.out
    assert "msg-2" in captured.out


def test_cli_chat_handles_exit_and_new(tmp_path: Path, capsys) -> None:
    log_path = tmp_path / "chat.jsonl"
    inputs = iter(["hello", "new", "exit"])
    outputs: list[str] = []

    def fake_input(prompt: str = "") -> str:
        outputs.append(prompt)
        return next(inputs)

    def fake_print(*args, **kwargs) -> None:
        outputs.append(" ".join(str(a) for a in args))

    fake_model = FakeChatModel(responses=["Hi there", "Fresh chat reply"])
    store = Store(data_dir="data", today="2026-12-21")

    code = main(
        ["chat", "--log-path", str(log_path)],
        model=fake_model,
        store=store,
        input_fn=fake_input,
        print_fn=fake_print,
    )

    assert code == 0
    joined = "\n".join(outputs)
    assert "Hi there" in joined
    assert "New chat started." in joined or "new chat" in joined.lower()

    # log file should include thread_id and message events
    rows = _read_lines(log_path)
    assert any(r.get("event") == "message_in" and r.get("thread_id") for r in rows)
    assert any(r.get("event") == "message_out" and r.get("thread_id") for r in rows)
