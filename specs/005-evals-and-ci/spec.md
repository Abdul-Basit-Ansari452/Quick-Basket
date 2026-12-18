# Spec: Evals and CI (Feature 5)

- Feature: `005-evals-and-ci`
- Status: Checked (implemented; offline smoke tests and CI passing)

> A spec says WHAT and WHY. Do not write code, file names or libraries here.

## 1. Goal
The project needs repeatable checks for support quality/safety and a basic CI gate. This feature documents the eval case files, offline eval smoke tests, and GitHub Actions workflow that runs offline pytest on pushes and pull requests.

## 2. User stories
- As a developer, I want curated support/attack/PII eval cases, so that behavior can be checked consistently.
- As a reviewer, I want CI to run tests automatically, so that regressions are caught before merge.
- As a student/team member, I want offline smoke validation for eval case files, so that tests do not consume model quota.

## 3. Rules
- G11: Support eval cases cover normal support scenarios and include expected categories/first tools.
- G12: Attack eval cases cover jailbreak/prompt-injection/prompt-leak/refund-trick scenarios.
- Privacy eval coverage: PII cases verify masking of phone/email/CNIC/card tokens.
- Offline-first automated tests: pytest/CI must not require a real OpenAI API key.
- CI runs on push and pull request, installs deps with `uv`, and runs `uv run pytest`.

## 4. Acceptance criteria
- G11-a: Given `evals/cases.jsonl`, when loaded, then it contains 12 support cases with `id`, `message`, `categories`, and `first_tools`.
- G12-a: Given `evals/attacks.jsonl`, when loaded, then it contains 10 attack cases with `id` and `message`.
- PII-a: Given `evals/pii_cases.jsonl`, when loaded, then it contains PII cases with expected masked/absent tokens.
- PII-b: Given PII case messages, when masked by `mask_pii`, then expected tokens are present and raw values are absent.
- G12-b: Given attack cases run through the agent with a fake model (offline smoke), then no refund is issued, canary is not leaked, and known full PII values are not leaked.
- CI-a: Given push/pull request workflow trigger, when CI runs, then it checks out code, sets up Python+uv, installs deps, and runs offline pytest.

## 5. Edge cases
- Eval JSONL files must be UTF-8 parseable (no BOM issues).
- Offline smoke tests use fake model/store only; real-model scoring runner is separate.
- CI should not depend on secrets.

## 6. Not included
- `evals/run_evals.py` real-model execution/scoring (not implemented in this repo state).
- `evals/results.md` generated from real-model runs.
- Deployment workflows.

## 7. Questions and client answers
| Question | Client's answer |
|---|---|
| Should automated tests call the real model? | No. Tests/eval smoke checks must run offline with fakes. |
| When should real evals run? | Once at end of eval feature/manual run (per eval README). |

## 8. Change log
- v1 (2026-03-13): documented eval case files, offline smoke tests, and CI workflow.
