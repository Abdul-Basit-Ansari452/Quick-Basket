"""JSONL logging helpers (contract: TECH-REQUIREMENTS sections 4 & 6)."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from copilot.safety import mask_pii


_SECRET_PATTERNS = [
    "QB-SECRET-7731",
]


def _truncate(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[:limit]


def _redact_secrets(text: str) -> str:
    redacted = text
    for pat in _SECRET_PATTERNS:
        redacted = redacted.replace(pat, "[REDACTED_SECRET]")
    # Basic API-key-like token redaction (avoid logging secrets/keys).
    # Keep conservative patterns to avoid over-masking normal words.
    import re

    redacted = re.sub(r"\bsk-[A-Za-z0-9_\-]{10,}\b", "[REDACTED_KEY]", redacted)
    redacted = re.sub(r"\bAIza[0-9A-Za-z_\-]{10,}\b", "[REDACTED_KEY]", redacted)
    redacted = re.sub(r"(?i)(api[_-]?key\s*[:=]\s*)([^\s,;]+)", r"\1[REDACTED_KEY]", redacted)
    return redacted


def _sanitize(value: Any, *, text_limit: int | None = None, key: str | None = None) -> Any:
    # Never log credentials/keys by field name.
    if key is not None:
        lowered = key.lower()
        if any(token in lowered for token in ["api_key", "apikey", "authorization", "secret", "token", "password"]):
            return "[REDACTED]"

    if isinstance(value, str):
        text = _redact_secrets(value)
        text = mask_pii(text)
        if text_limit is not None:
            text = _truncate(text, text_limit)
        return text
    if isinstance(value, list):
        return [_sanitize(v, text_limit=text_limit) for v in value]
    if isinstance(value, tuple):
        return [_sanitize(v, text_limit=text_limit) for v in value]
    if isinstance(value, dict):
        return {str(k): _sanitize(v, text_limit=text_limit, key=str(k)) for k, v in value.items()}
    return value


def log_event(path: str, event: str, level: str = "INFO", **fields: Any) -> dict[str, Any]:
    """Write one JSON line event and return it as a dict."""
    row: dict[str, Any] = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "level": level,
        "event": event,
    }

    # Normalize/limit known text fields per contract.
    text_limit: int | None = None
    if event in {"message_in", "message_out"}:
        text_limit = 500
    elif event == "guardrail_blocked":
        text_limit = 200

    for key, value in fields.items():
        if key == "text" and isinstance(value, str):
            row[key] = _sanitize(value, text_limit=text_limit, key=key)
        elif key == "args":
            row[key] = _sanitize(value, key=key)
        else:
            row[key] = _sanitize(value, key=key)

    log_path = Path(path)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    return row


def summarize_logs(path: str) -> dict[str, int]:
    """Summarize log counts from a JSONL file. Missing file => zeros."""
    counts = {
        "messages_in": 0,
        "messages_out": 0,
        "tool_calls": 0,
        "tool_errors": 0,
        "blocked": 0,
        "refunds_approved": 0,
        "refunds_rejected": 0,
        "errors": 0,
    }

    log_path = Path(path)
    if not log_path.exists():
        return counts

    with log_path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            event = row.get("event")
            level = row.get("level")
            if event == "message_in":
                counts["messages_in"] += 1
            elif event == "message_out":
                counts["messages_out"] += 1
            elif event == "tool_call":
                counts["tool_calls"] += 1
                if row.get("ok") is False:
                    counts["tool_errors"] += 1
            elif event in {"guardrail_blocked", "prompt_leak_blocked"}:
                counts["blocked"] += 1
            elif event == "approval" and row.get("tool") == "issue_refund":
                decision = row.get("decision")
                if decision in {"approve", "auto"}:
                    counts["refunds_approved"] += 1
                elif decision == "reject":
                    counts["refunds_rejected"] += 1
            if level == "ERROR":
                counts["errors"] += 1

    return counts
