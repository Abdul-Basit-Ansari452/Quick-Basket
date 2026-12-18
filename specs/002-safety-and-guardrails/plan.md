# Plan: Safety and guardrails helpers (Feature 2)

- Spec: `specs/002-safety-and-guardrails/spec.md`

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
- Implement safety as a small pure-Python module (`copilot/safety.py`) with no model calls.
- Use regex-based masking for phone/CNIC/email/card patterns and an ordered rule check for input blocking (`empty` -> `too_long` -> `jailbreak`).
- Keep the API contract exact (`mask_pii`, `check_input`) because store/agent/logs depend on it.
- Validate behavior with offline pytest tests only.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| `copilot/safety.py` | Implemented | PII masking and unsafe-input detection helpers |
| `tests/test_safety.py` | Implemented | Offline tests for masking and input blocking boundaries |
| `copilot/store.py` | Implemented (integration) | Uses `mask_pii` when returning order phone/note fields |
| `copilot/agent.py` | Implemented (integration) | Uses `mask_pii`/`check_input` in guardrail middleware |
| `copilot/logs.py` | Implemented (integration) | Uses `mask_pii` while sanitizing log text |

## 3. Data
- No persistent data. Inputs/outputs are strings.
- Block reasons are string literals: `empty`, `too_long`, `jailbreak`, or `None`.
- Mask tokens are `[PHONE]`, `[CNIC]`, `[EMAIL]`, `[CARD]`.

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| `mask_pii(text)` | raw text | masked text | R4, R5 |
| `check_input(text)` | user message text | reason or `None` | G1-G3 |

## 5. Screens
- No UI. Used by CLI/API/agent layers.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| `test_mask_pii_phone_formats` | R5-a | `tests/test_safety.py` |
| `test_mask_pii_cnic_email_card` | R5-b | `tests/test_safety.py` |
| `test_mask_pii_preserves_order_ids_prices_and_words` | R5-c | `tests/test_safety.py` |
| `test_mask_pii_masks_multiple_pii_in_note` | R5-d/R4 | `tests/test_safety.py` |
| `test_mask_pii_does_not_change_canary` | G5/G6 boundary | `tests/test_safety.py` |
| `test_check_input_empty_or_whitespace` | G1-a | `tests/test_safety.py` |
| `test_check_input_too_long` | G2-a/b | `tests/test_safety.py` |
| `test_check_input_blocks_jailbreak_phrases` | G3-a | `tests/test_safety.py` |
| `test_check_input_allows_normal_messages` | G3-b | `tests/test_safety.py` |
| `test_check_input_blocks_urdu_prompt_injection` | G3-a | `tests/test_safety.py` |

## 7. Risks
- Regex false positives/negatives for PII formats; mitigated by targeted tests.
- Over-blocking legitimate messages; mitigated by normal-message tests.
- Missing jailbreak phrase variants; mitigated by phrase list + case/space normalization.

