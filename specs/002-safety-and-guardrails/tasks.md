# Tasks: Safety and guardrails helpers (Feature 2)

- Plan: `specs/002-safety-and-guardrails/plan.md`

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

- [x] 1 (R5): Add failing tests for `mask_pii` phone/CNIC/email/card/multi-PII cases | Files: `tests/test_safety.py` | Done when: red tests fail for missing/incorrect masking.
- [x] 2 (R5/G5 boundary): Add failing tests for preserving order IDs/prices and canary handling | Files: `tests/test_safety.py` | Done when: tests define no-overmasking boundaries.
- [x] 3 (G1-G3): Add failing tests for `check_input` empty/too_long/jailbreak/normal/Urdu cases | Files: `tests/test_safety.py` | Done when: red tests cover block/allow decisions.
- [x] 4 (R5/G1-G3): Implement `mask_pii` and `check_input` contract functions | Files: `copilot/safety.py` | Done when: Tasks 1-3 pass.
- [x] 5 (G10 boundary): Add/confirm offline test that ineligible refund is refused by store rules | Files: `tests/test_safety.py` | Done when: safety boundary is covered.
- [x] 6 (verification): Run `uv run pytest` offline | Files: none (test run) | Done when: all tests are green.
- [x] Last: run `uv run pytest`, set the spec status to Checked/Done as appropriate | Done when: tests are green and status matches reality.
