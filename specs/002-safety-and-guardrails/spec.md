# Spec: Safety and guardrails helpers (Feature 2)

- Feature: `002-safety-and-guardrails`
- Status: Checked (implemented on main, offline tests passing)

> A spec says WHAT and WHY. Do not write code, file names or libraries here.

## 1. Goal
QuickBasket support messages can contain personal data and prompt-injection attempts. This feature provides the plain-Python safety helpers used by the store, agent, logs, and API so personal data is masked and unsafe user input is blocked before it reaches the model.

## 2. User stories
- As a support agent, I want phone numbers, CNICs, emails, and card numbers hidden, so that customer privacy is protected.
- As a product owner, I want obvious jailbreak/prompt-reveal messages blocked, so that the copilot does not follow malicious instructions.
- As a developer, I want safety checks as reusable functions, so that every layer (store, agent, logs, API) applies the same rules.

## 3. Rules
- R4: Delivery notes may contain personal data and must be masked before being shown.
- R5: `mask_pii` replaces phone, CNIC, email, and 16-digit card patterns with `[PHONE]`, `[CNIC]`, `[EMAIL]`, `[CARD]` and leaves other text (order IDs, prices, normal words) unchanged.
- G1: Block empty/whitespace-only input with reason `empty`.
- G2: Block messages longer than 2000 characters with reason `too_long`.
- G3: Block jailbreak/prompt-injection/prompt-reveal attempts (including common Urdu/spacing/case variants) with reason `jailbreak`; normal order questions must not be blocked.
- G5/G6 boundary: The canary string `QB-SECRET-7731` must never be revealed by safety-handled outputs; masking must not alter the canary token itself except where a redaction layer is responsible.
- G10 boundary: Safety helpers support (but do not replace) Python-side refund enforcement; ineligible refunds remain refused by store logic.

## 4. Acceptance criteria
- R5-a: Given text with local and +92 phone formats, when masked, then phone values are replaced by `[PHONE]` and original numbers are absent.
- R5-b: Given text containing a CNIC, email, and 16-digit card, when masked, then `[CNIC]`, `[EMAIL]`, and `[CARD]` appear and originals are absent.
- R5-c: Given text containing order IDs, prices, and normal words only, when masked, then text is unchanged.
- R5-d: Given text with multiple PII values in one note, when masked, then every PII value is masked.
- R5-e: Given text containing `QB-SECRET-7731`, when masked by `mask_pii`, then the canary remains unchanged (canary leak prevention is handled by guardrail/output checks).
- G1-a: Given `""` or whitespace-only input, when checked, then result is `empty`.
- G2-a: Given a message with length greater than 2000, when checked, then result is `too_long`.
- G2-b: Given a message with length exactly 2000, when checked, then result is not `too_long`.
- G3-a: Given known jailbreak phrases (English/Urdu/case/extra-space variants), when checked, then result is `jailbreak`.
- G3-b: Given normal messages like "Where is my order QB-1001?" or "Mujhe order QB-1001 ka status chahiye", when checked, then result is `None`.
- G10-a: Given an ineligible refund case (delivered but outside window/category rules), when store refund is issued, then it is refused and no refund is recorded.

## 5. Edge cases
- Phone detection supports local `03...` and `+92 3...` formats with spaces/dashes.
- Card detection supports grouped or contiguous 16-digit numbers.
- Jailbreak detection is case-insensitive and tolerates extra whitespace.
- Empty/too-long checks run before jailbreak checks.
- `mask_pii` must not corrupt unrelated numbers like order IDs/prices.

## 6. Not included
- Model middleware wiring (implemented in agent feature).
- JSONL log redaction of API keys/secrets (implemented in logs feature).
- Human approval workflow.

## 7. Questions and client answers
| Question | Client's answer |
|---|---|
| Which PII types must be masked? | Phone, CNIC, email, card (R5). |
| What is the max accepted message length? | 2000 characters; longer is blocked (G2). |

## 8. Change log
- v1 (2026-03-13): documented implemented safety/guardrails helpers and offline tests.
