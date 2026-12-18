# Plan: Store, privacy, and support tools (Feature 1)

- Spec: `specs/001-store-and-tools/spec.md`

> A plan says HOW. Do not add new rules here. If a rule is missing, add it to the spec first.

## 1. Approach
- Implement Feature 1 as plain Python (no model calls): `copilot/safety.py` for PII masking/input checks and `copilot/store.py` for data loading, normalization, lookups, refund/ticket rules.
- Follow TDD: write failing pytest cases per acceptance criterion (using `tests/fakes.py` only where needed; no real model/network), then implement minimal code to pass.
- Keep all business/money rules in `store.py` (especially refund eligibility and `issue_refund` re-check) and keep functions pure/deterministic where possible.
- Use only made-up data from `data/orders.json` and `data/products.json`; do not mutate source data files. Store instances hold their own in-memory tickets/refunds.
- Align all names/signatures/return shapes with TECH-REQUIREMENTS.md section 4 so later agent/tools/logging features can plug in without contract changes.

## 2. Files
| File | New or changed | What it does |
|---|---|---|
| `specs/001-store-and-tools/spec.md` | New | Feature spec (WHAT/WHY/rules/acceptance criteria) |
| `specs/001-store-and-tools/plan.md` | New | Implementation plan (HOW), file/function/test mapping |
| `specs/001-store-and-tools/tasks.md` | New | TDD task checklist for implementation phase |
| `copilot/safety.py` | New (later task) | `mask_pii`, `check_input` per contract |
| `copilot/store.py` | New (later task) | `normalize_order_id`, `Store` and methods per contract |
| `tests/test_store.py` | New (later task) | Pytest cases for R1-R18/store contract |
| `tests/test_setup.py` | Existing | Setup contract checks (already present); keep passing |
| `tests/fakes.py` | Existing | Fake model for tests (no network); reuse only if needed |

## 3. Data
- Source data (read-only): `data/orders.json` (25 orders), `data/products.json` (20 products).
- Store instance state (in-memory, per instance):
  - `tickets`: list of dicts like `{"ticket_id": "T-0001", "summary": "Missing item", "category": "delivery_problem", "priority": "high", "order_id": "QB-1001"}`
  - `refunds`: list of dicts like `{"refund_id": "RF-0001", "order_id": "QB-1001", "sku": "MILK-001", "reason": "damaged", "amount": 450}`
  - counters for next ticket/refund number (instance-only)
- Date input for refund window checks: `today` string `"YYYY-MM-DD"` (from constructor arg or `store_today()`).

## 4. Functions
| Function | Input | Output | Rules |
|---|---|---|---|
| `mask_pii(text)` | `text: str` | masked `str` | R4, R5, L4 support |
| `check_input(text)` | `text: str` | `"empty" \| "too_long" \| "jailbreak" \| None` | G1, G2 (contract in section 4; used by Feature 3) |
| `normalize_order_id(text)` | `text: str` | `"QB-1001"` or `None` | R1 |
| `Store.__init__(data_dir="data", today=None)` | data folder, optional date string | Store instance | R18, S4 date source via `store_today()` when `None` |
| `Store.get_order(order_id)` | order ID text | order dict or `None` | R1-R4 |
| `Store.find_products(query)` | query text | list[dict] (max 5) | R6 |
| `Store.check_refund(order_id, sku, reason)` | order ID, SKU, reason | `{"eligible": bool, "amount": int, "message": str}` | R7-R13 |
| `Store.issue_refund(order_id, sku, reason)` | order ID, SKU, reason | `{"ok": True, "refund_id": ..., "amount": ...}` or `{"ok": False, "error": ...}` | R7-R14, G10 |
| `Store.create_ticket(summary, category, priority, order_id=None)` | summary/category/priority/optional order ID | `{"ok": True, "ticket_id": ...}` or `{"ok": False, "error": ...}` | R15-R17 |
| `Store.list_tickets()` | none | list[dict] | R17, R18 |
| `Store.list_refunds()` | none | list[dict] | R14, R18 |

## 5. Screens
- No UI in this feature. This feature is Python modules/functions only.
- Later Feature 2 will expose behavior via `copilot/cli.py` chat/triage/logs commands; this plan preserves the exact names for that integration.

## 6. Test plan
| Test name | Checks criterion | Test file |
|---|---|---|
| `test_R1_normalizes_common_order_id_formats` | R1-a/b/c | `tests/test_store.py` |
| `test_R1_rejects_invalid_order_id` | R1-d | `tests/test_store.py` |
| `test_R2_get_order_returns_expected_shape` | R2-a | `tests/test_store.py` |
| `test_R2_unknown_order_returns_none` | R2-b | `tests/test_store.py` |
| `test_R3_masks_phone_in_order_lookup` | R3-a | `tests/test_store.py` |
| `test_R4_masks_pii_in_delivery_note` | R4-a | `tests/test_store.py` |
| `test_R5_mask_pii_phone_formats` | R5-a | `tests/test_store.py` |
| `test_R5_mask_pii_cnic_email_card` | R5-b | `tests/test_store.py` |
| `test_R5_mask_pii_preserves_order_ids_and_prices` | R5-c | `tests/test_store.py` |
| `test_R6_find_products_case_insensitive_and_shape` | R6-a | `tests/test_store.py` |
| `test_R6_find_products_limits_to_five` | R6-b | `tests/test_store.py` |
| `test_R6_find_products_empty_query_returns_empty` | R6-c | `tests/test_store.py` |
| `test_R7_non_delivered_order_not_refundable` | R7-a | `tests/test_store.py` |
| `test_R8_missing_or_case_mismatched_sku_handling` | R8-a/b | `tests/test_store.py` |
| `test_R9_reason_normalization_and_validation` | R9-a/b | `tests/test_store.py` |
| `test_R10_reason_category_matrix` | R10-a/b | `tests/test_store.py` |
| `test_R11_refund_time_windows` | R11-a/b/c | `tests/test_store.py` |
| `test_R12_refund_amount_excludes_delivery_fee` | R12-a | `tests/test_store.py` |
| `test_R13_duplicate_refund_same_item_line_rejected` | R13-a | `tests/test_store.py` |
| `test_R14_issue_refund_success_and_failure` | R14-a/b/c | `tests/test_store.py` |
| `test_R15_create_ticket_validation` | R15-a/b/c | `tests/test_store.py` |
| `test_R16_ticket_category_priority_validation` | R16-a | `tests/test_store.py` |
| `test_R17_ticket_number_sequence` | R17-a | `tests/test_store.py` |
| `test_R18_store_state_is_isolated` | R18-a | `tests/test_store.py` |

(Exact test names may be split further during implementation, but each acceptance criterion will map to at least one test.)

## 7. Risks
- PII regexes can over-mask or miss formats; mitigate with explicit R5 test cases and preserving order IDs/prices.
- Date boundary bugs (day 0/7/8) can cause wrong refunds; mitigate with fixed `today` values in tests.
- Accidental global state would leak tickets/refunds across stores; mitigate with R18 isolation test.
- Contract drift (names/shapes) would break hidden tests; mitigate by copying section 4 names exactly and avoiding extra required params.
