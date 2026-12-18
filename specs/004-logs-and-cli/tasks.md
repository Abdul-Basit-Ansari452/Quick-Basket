# Tasks: Logs and CLI (Feature 4)

- Plan: `specs/004-logs-and-cli/plan.md`

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

- [x] 1 (L1-L4): Add failing tests for JSONL `log_event` shape, thread_id, PII masking, and truncation | Files: `tests/test_logs_and_cli.py` | Done when: red tests fail before logs module exists.
- [x] 2 (L6): Add failing tests for secret/API-key redaction in logged fields | Files: `tests/test_logs_and_cli.py` | Done when: red tests detect leaks.
- [x] 3 (L7): Add failing tests for `summarize_logs` counts and missing-file zeros | Files: `tests/test_logs_and_cli.py` | Done when: red tests cover summary contract.
- [x] 4 (L8/R27): Add failing tests for CLI `logs`, `logs --last`, and `chat` (`new`/`exit`) with injected fake deps | Files: `tests/test_logs_and_cli.py` | Done when: red tests fail before CLI exists.
- [x] 5 (L1-L7): Implement `copilot/logs.py` (`log_event`, `summarize_logs`) | Files: `copilot/logs.py` | Done when: log tests pass.
- [x] 6 (L8): Implement `copilot/cli.py` commands and chat loop | Files: `copilot/cli.py` | Done when: CLI tests pass.
- [x] 7 (verification): Run `uv run pytest` offline | Files: none (test run) | Done when: all tests are green.
- [x] Last: run `uv run pytest`, set the spec status to Checked/Done as appropriate | Done when: tests are green and status matches reality.
