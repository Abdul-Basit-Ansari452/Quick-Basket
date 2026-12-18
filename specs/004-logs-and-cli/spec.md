# Spec: Logs and CLI (Feature 4)

- Feature: `004-logs-and-cli`
- Status: Checked (implemented on main, offline tests passing)

> A spec says WHAT and WHY. Do not write code, file names or libraries here.

## 1. Goal
QuickBasket staff and developers need a simple way to run the copilot and inspect what happened. This feature provides JSONL logging and a CLI so chats can be run locally, events are recorded safely, and logs can be summarized or tailed.

## 2. User stories
- As a developer, I want structured JSONL logs for chat/tool/approval/error events, so that I can debug behavior.
- As a security-conscious developer, I want PII and secrets redacted in logs, so that logs do not leak sensitive data.
- As a support staff member, I want a CLI chat command, so that I can interact with the copilot from terminal.
- As a developer, I want log summary/last-lines commands, so that I can quickly inspect runs.

## 3. Rules
- L1: Logs are JSON Lines (one JSON object per line).
- L2: Every event includes `time`, `level`, and `event`; chat-related events include `thread_id`.
- L3: Event names include contract events such as `message_in`, `message_out`, `tool_call`, `approval`, `guardrail_blocked`, `prompt_leak_blocked`, `chat_flagged`, `error`.
- L4: Message text is truncated (500 chars for message in/out, 200 for guardrail-blocked text) and masked for PII.
- L6: Never log API keys or raw secrets (including canary/known key patterns); redact sensitive fields.
- L7: `summarize_logs(path)` returns required count keys and zeros when file is missing.
- L8/R27: CLI provides `chat` and `logs` commands (`--last N` supported) and a `triage` command entrypoint per contract; chat supports `new` and `exit`.
- Contract: function names `log_event` and `summarize_logs` and CLI behavior must match TECH-REQUIREMENTS.

## 4. Acceptance criteria
- L1-a: Given a log event, when `log_event` is called, then it creates/appends one JSON line and returns the event dict.
- L2-a: Given a message event, when logged, then it contains `time`, `level`, `event`, and `thread_id`.
- L4-a: Given a long message containing PII, when logged, then PII is masked and text is truncated to 500 chars.
- L4-b: Given a guardrail blocked event with long/PII text, when logged, then text is masked and truncated to 200 chars.
- L6-a: Given event fields containing API-key/canary/secret-like values, when logged, then raw secrets are not present in the saved JSON.
- L7-a: Given a log file with known events, when summarized, then counts for messages, tool calls/errors, blocked, approvals, and errors match.
- L7-b: Given a missing log file, when summarized, then all summary counts are zero.
- L8-a: Given CLI `logs --path ...`, when run, then JSON summary is printed.
- L8-b: Given CLI `logs --path ... --last 2`, when run, then only the last 2 log lines are printed.
- L8-c: Given CLI `chat` with injected fake model/store/input/print functions, when user enters message, `new`, then `exit`, then command exits cleanly and logs `message_in`/`message_out` with thread IDs.

## 5. Edge cases
- Missing logs file for `--last` returns without crashing.
- Invalid JSON lines are ignored by summarizer and passed through safely by `--last` printer fallback.
- Sensitive nested args (e.g. tool args) are masked/redacted.
- Chat errors are logged as `error` events and a friendly fallback reply is printed.

## 6. Not included
- Real-model eval runner.
- Full agent-internal tool/guardrail event instrumentation for every middleware path.
- Web UI.

## 7. Questions and client answers
| Question | Client's answer |
|---|---|
| What log format is required? | JSON Lines, one object per line (L1). |
| Which CLI commands are required? | `chat`, `logs`, and `triage` (contract). |

## 8. Change log
- v1 (2026-03-13): documented implemented logs/CLI behavior and offline tests.
