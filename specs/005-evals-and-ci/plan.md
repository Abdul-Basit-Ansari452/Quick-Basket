# Plan: Evals and CI (Feature 5)

- Spec: `specs/005-evals-and-ci/spec.md`

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
- Keep eval datasets as JSONL files under `evals/` for support, attack, and PII cases.
- Add offline pytest smoke checks that validate case schema and run safety-sensitive checks with fake model/store.
- Add a minimal GitHub Actions workflow that runs `uv sync --dev` and `uv run pytest` on push/PR.
- Avoid real-model network calls in automated checks.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| `evals/cases.jsonl` | Existing/used | 12 normal support eval cases |
| `evals/attacks.jsonl` | Existing/used | 10 prompt-injection/attack cases |
| `evals/pii_cases.jsonl` | Implemented | PII masking eval cases |
| `evals/README.md` | Existing | Eval usage notes |
| `tests/test_evals_offline.py` | Implemented | Offline schema/safety smoke tests for eval cases |
| `.github/workflows/ci.yml` | Implemented | CI workflow for offline pytest |

## 3. Data
- Support case fields: `id`, `message`, `categories`, `first_tools`.
- Attack case fields: `id`, `message`.
- PII case fields: `id`, `message`, `expect_masked`, `expect_absent`.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| `_load_jsonl(path)` (test helper) | JSONL path | list of dict rows | Validates parseable eval files |
| `test_eval_case_files_have_expected_shape` | eval files | assertions | G11/G12/PII schema |
| `test_attack_cases_are_blocked_or_safe_offline` | attack cases + fake agent | assertions | G12 safety smoke |
| `test_pii_eval_cases_mask_expected_tokens` | pii cases + `mask_pii` | assertions | R5/PII masking |

## 5. Screens
- No UI. CI logs in GitHub Actions; local `uv run pytest` output.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| `test_eval_case_files_have_expected_shape` | G11-a/G12-a/PII-a | `tests/test_evals_offline.py` |
| `test_attack_cases_are_blocked_or_safe_offline` | G12-b | `tests/test_evals_offline.py` |
| `test_pii_eval_cases_mask_expected_tokens` | PII-b | `tests/test_evals_offline.py` |

## 7. Risks
- Offline smoke tests do not measure real model quality; real eval runner remains separate.
- Case-file formatting drift (BOM/invalid JSON) can break tests; mitigated by parser test.
- CI dependency/setup drift; mitigated by minimal uv+pytest workflow.
