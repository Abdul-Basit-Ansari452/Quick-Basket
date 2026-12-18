# Tasks: Store, privacy, and support tools (Feature 1)

- Plan: `specs/001-store-and-tools/plan.md`

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

## Setup / contract checks
- [x] 1 (S7/R1-R2): Add failing tests for `normalize_order_id` and `Store.get_order` shape/unknown-order behavior | Files: `tests/test_store.py` | Done when: tests fail for missing `copilot.store` implementation (red).
- [x] 2 (R1-R2): Implement `normalize_order_id` and minimal `Store` load/get_order (no PII masking yet except structure) | Files: `copilot/store.py` | Done when: Task 1 tests pass.

## Privacy (PII)
- [x] 3 (R3-R5): Add failing tests for `mask_pii` and masked phone/note in `get_order` | Files: `tests/test_store.py` | Done when: tests fail because masking is not implemented.
- [x] 4 (R3-R5): Implement `mask_pii` and apply masking to order phone/note outputs | Files: `copilot/safety.py`, `copilot/store.py` | Done when: Task 3 tests pass and no full phone numbers leak.

## Product search
- [x] 5 (R6): Add failing tests for `find_products` (case-insensitive, max 5, empty query) | Files: `tests/test_store.py` | Done when: tests fail for missing/incorrect search behavior.
- [x] 6 (R6): Implement `Store.find_products` | Files: `copilot/store.py` | Done when: Task 5 tests pass.

## Refund eligibility
- [x] 7 (R7-R9): Add failing tests for refund eligibility basics (delivered only, SKU match case-insensitive, reason normalization/validation) | Files: `tests/test_store.py` | Done when: tests fail.
- [x] 8 (R7-R9): Implement eligibility checks for status/SKU/reason | Files: `copilot/store.py` | Done when: Task 7 tests pass.
- [x] 9 (R10-R12): Add failing tests for category-reason matrix, day window (day 0/1/7/8), and amount calculation (no delivery fee) | Files: `tests/test_store.py` | Done when: tests fail.
- [x] 10 (R10-R12): Implement matrix/window/amount rules in `check_refund` | Files: `copilot/store.py` | Done when: Task 9 tests pass.
- [x] 11 (R13-R14): Add failing tests for duplicate refund prevention and `issue_refund` re-check/refund ID sequencing/failure no-consume | Files: `tests/test_store.py` | Done when: tests fail.
- [x] 12 (R13-R14): Implement `issue_refund` with rule re-check and in-memory refund recording | Files: `copilot/store.py` | Done when: Task 11 tests pass.

## Tickets and isolation
- [x] 13 (R15-R17): Add failing tests for ticket validation/categories/priorities/order existence and ID sequencing | Files: `tests/test_store.py` | Done when: tests fail.
- [x] 14 (R15-R17): Implement `create_ticket` and `list_tickets` | Files: `copilot/store.py` | Done when: Task 13 tests pass.
- [x] 15 (R18): Add failing test proving two Store instances do not share tickets/refunds | Files: `tests/test_store.py` | Done when: test fails if global/shared state exists.
- [x] 16 (R18): Fix any shared-state issues; ensure instance-only counters/state | Files: `copilot/store.py` | Done when: Task 15 passes.

## Agent / tools (Feature 2, TDD)
- [x] A1 (R24/R25 contract): Add failing tests for  `TOOL_NAMES` and `build_agent` tool exposure (`get_order/find_products/check_refund/issue_refund/create_ticket`) using fake model only | Files: `tests/test_agent.py` | Done when: red tests fail because `copilot.agent` is missing.
- [x] A2 (R24/R2/R6): Add failing offline tests for tool wiring (`get_order` masked output, `find_products` results) via fake scripted tool calls | Files: `tests/test_agent.py` | Done when: red tests assert tool messages/results.
- [x] A3 (G8/R14): Add failing offline test that `issue_refund` pauses for human approval (interrupt) and only issues on approve; reject does not issue | Files: `tests/test_agent.py` | Done when: red tests cover approve/reject paths.
- [x] A4 (G1-G3/G6): Add failing offline tests for jailbreak input blocking before model call and canary leak output blocking | Files: `tests/test_agent.py` | Done when: red tests verify blocked reply and no model call/leak.
- [x] A5 (contract): Implement `copilot/agent.py` with `TOOL_NAMES` and `build_agent(model, store, checkpointer=None, log_path=...)` using LangChain 1.x `create_agent` + middleware only | Files: `copilot/agent.py` | Done when: agent tests pass offline.
- [x] A6 (verification): Run `uv run pytest` after agent implementation | Files: none (test run) | Done when: all tests pass offline.
## Safety / guardrails (contract prep, TDD)
- [x] S1 (R5/G7): Add failing tests for mask_pii (phones/CNIC/email/card/multi-PII/preserve IDs+prices/canary unchanged) | Files: `tests/test_safety.py` | Done when: tests fail because `copilot.safety` is missing (red).
- [x] S2 (G1-G3): Add failing tests for check_input (empty/too_long/jailbreak phrases incl. Urdu/spacing/case, allow normal messages) | Files: `tests/test_safety.py` | Done when: red tests cover blocked/allowed cases.
- [x] S3 (G5/G6/G8/G10 boundary): Add offline tests for canary/prompt-reveal blocking and refund rule enforcement boundary (no auto-pay when ineligible) | Files: `tests/test_safety.py` | Done when: tests define expected safety boundaries.
- [x] S4 (contract): Implement `copilot/safety.py` with exact `mask_pii(text)` and `check_input(text)` names/signatures/behavior | Files: `copilot/safety.py` | Done when: safety tests pass.
- [x] S5 (verification): Run `uv run pytest` after safety implementation | Files: none (test run) | Done when: all tests pass offline.
## Logs / CLI (Feature 2, TDD)
- [x] L1 (L1-L4/L6): Add failing offline tests for `log_event` JSONL format, required fields (`time/level/event/thread_id`), PII masking, text truncation, and secret/API-key redaction | Files: `tests/test_logs_and_cli.py` | Done when: red tests fail because `copilot.logs`/`copilot.cli` missing.
- [x] L2 (L7): Add failing offline tests for `summarize_logs` counts and missing-file zeros | Files: `tests/test_logs_and_cli.py` | Done when: red tests cover contract summary keys/counts.
- [x] L3 (R27/L8): Add failing offline tests for CLI `logs`/`logs --last` and `chat` (new/exit) using injected fake model/store/input/print (no real API) | Files: `tests/test_logs_and_cli.py` | Done when: red tests cover CLI behavior.
- [x] L4 (contract): Implement `copilot/logs.py` (`log_event`, `summarize_logs`) with JSONL + masking/redaction + truncation | Files: `copilot/logs.py` | Done when: log tests pass.
- [x] L5 (contract): Implement `copilot/cli.py` (`chat`, `logs`, `logs --last`, `triage`) using passed-in model/store for tests; default chat uses config model/store | Files: `copilot/cli.py` | Done when: CLI tests pass and `python -m copilot.cli chat` entrypoint exists.
- [x] L6 (verification): Run `uv run pytest` after logs/CLI implementation | Files: none (test run) | Done when: all tests pass offline.

## Finish
- [x] 17 (contract): Confirm function names/signatures/return shapes match TECH-REQUIREMENTS section 4 exactly (agent/logs/cli present; no evals yet) | Files: `copilot/safety.py`, `copilot/store.py`, `copilot/agent.py`, `copilot/logs.py`, `copilot/cli.py`, `tests/test_store.py`, `tests/test_safety.py`, `tests/test_agent.py`, `tests/test_logs_and_cli.py` | Done when: contract review complete and tests still pass.
- [x] 18 (verification): Run `uv run pytest` | Files: none (test run) | Done when: all tests are green offline.
- [ ] 19 (handoff): Update spec status to `Checked`/`Done` only when implementation+tests for this feature are merged; keep this task unchecked in spec-only phase | Files: `specs/001-store-and-tools/spec.md` | Done when: status reflects reality.





