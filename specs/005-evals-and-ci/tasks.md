# Tasks: Evals and CI (Feature 5)

- Plan: `specs/005-evals-and-ci/plan.md`

> Each task takes 30 minutes or less. Write tests before code. Tick [x] only when the check passes.

- [x] 1 (G11/G12): Confirm/add support and attack eval case files in JSONL format | Files: `evals/cases.jsonl`, `evals/attacks.jsonl` | Done when: case files exist with expected fields.
- [x] 2 (PII): Add PII eval cases for phone/email/CNIC/card masking | Files: `evals/pii_cases.jsonl` | Done when: PII cases include expected masked/absent tokens.
- [x] 3 (offline): Add failing/offline smoke tests for eval case shape and PII masking checks | Files: `tests/test_evals_offline.py` | Done when: tests validate case files without real API.
- [x] 4 (G12 offline): Add offline smoke test that runs attacks through fake-model agent and asserts no refund/canary/PII leak | Files: `tests/test_evals_offline.py` | Done when: offline safety smoke passes.
- [x] 5 (CI): Add GitHub Actions workflow to run `uv sync --dev` and `uv run pytest` on push/PR | Files: `.github/workflows/ci.yml` | Done when: workflow is present and offline-safe.
- [x] 6 (verification): Run `uv run pytest` offline | Files: none (test run) | Done when: all tests are green.
- [x] Last: run `uv run pytest`, set the spec status to Checked/Done as appropriate | Done when: tests are green and status matches reality.
