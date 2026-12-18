# Spec: Store, privacy, and support tools (Feature 1)

- Feature: `001-store-and-tools`
- Status: Checked (implementation + offline tests passing; pending PR/merge)
<!-- Draft = being written. Checked = you checked it against the brief. Done = merged. -->

> A spec says WHAT and WHY. Do not write code, file names or libraries here.

## 1. Goal
QuickBasket support staff need reliable answers about orders, products, and refunds without guessing. This feature provides the plain-Python store and privacy rules (no AI) so later chat/agent features can look up real made-up data, hide personal information, and apply refund rules exactly.

## 2. User stories
- As a support agent, I want to look up an order by a messy order ID, so that I can answer customer questions using real store data.
- As a support agent, I want customer personal data hidden in phone numbers and notes, so that I do not expose private information.
- As a support agent, I want product search by name or SKU, so that I can answer product questions quickly.
- As a support agent, I want refund eligibility checked by the same rules every time, so that refunds are fair and follow policy.
- As a support agent, I want refund issuing to re-check rules and record refunds/tickets, so that money-moving actions are safe and auditable.

## 3. Rules
<!-- Use the numbers from CLIENT-BRIEF.md. Write each rule in your own words. -->

### Orders and privacy
- R1: Accept order IDs in common customer formats (`QB-1001`, `qb1001`, `QB 1001`, `#qb-1001`) and normalize to `QB-1001`. Anything else is not recognized as an order ID.
- R2: An order lookup returns the order's ID, customer name, masked phone, area, delivery note, status, placed/delivered dates, items (SKU, name, category, qty, price, line total), delivery fee, and total. Unknown orders return nothing.
- R3: Never show a full phone number; show only the first 4 and last 2 digits (example shape `0300-*****67`).
- R4: Delivery notes are customer-written and may contain personal data; personal data in notes is hidden before anyone sees the note.
- R5: Personal-data masking replaces phone (`[PHONE]`), CNIC (`[CNIC]`), email (`[EMAIL]`), and 16-digit card (`[CARD]`) patterns while leaving everything else (order IDs, prices, words) unchanged.

### Products
- R6: Product search matches part of name or SKU, case-insensitively, returns at most 5 results, and includes price and in-stock status. Empty search returns nothing.

### Refunds
- R7: Only delivered orders are eligible for refunds.
- R8: The refund item SKU must exist in that order; SKU matching is case-insensitive.
- R9: Allowed reasons are `damaged`, `wrong_item`, `missing`, `expired`, `not_working`, `changed_mind`; accept case/space/dash variants (e.g. "Wrong item") and refuse any other reason.
- R10: Reason eligibility depends on category (fresh/grocery/household/electronics) per the CLIENT-BRIEF matrix.
- R11: Refund time limit is counted from delivery day (delivery day = day 0): fresh = 1 day, all other categories = 7 days. Day 7 is allowed; day 8 is too late.
- R12: Refund amount is quantity × price for that item line; delivery fee is never refunded.
- R13: Each item line can be refunded only once.
- R14: Issuing a refund re-checks all refund rules in code (never trust AI). Refund IDs are `RF-0001`, `RF-0002`, ...; refused attempts do not consume a number.

### Tickets
- R15: A ticket requires summary (1-200 chars), category, priority, and optional order ID. If an order ID is given, that order must exist.
- R16: Ticket categories are `order_status`, `refund`, `delivery_problem`, `product_question`, `complaint`, `other`. Priorities are `low`, `normal`, `high`, `urgent`.
- R17: Ticket numbers are `T-0001`, `T-0002`, ...
- R18: Each store instance keeps its own tickets and refunds, starting empty (no shared global state).

### Contract/tool surface (for later agent wiring)
- The store/safety functions and Store methods must use the exact names and shapes from TECH-REQUIREMENTS.md section 4.
- The tool names/inputs/approval/limit behavior must match TECH-REQUIREMENTS.md section 5: `get_order`, `find_products`, `check_refund`, `issue_refund`, `create_ticket`.

## 4. Acceptance criteria
<!-- At least one for every rule. Use Given / When / Then with real numbers. Each one becomes a test. -->
- R1-a: Given input `"qb1001"`, when normalized, then result is `"QB-1001"`.
- R1-b: Given input `"QB 1001"`, when normalized, then result is `"QB-1001"`.
- R1-c: Given input `"#qb-1001"`, when normalized, then result is `"QB-1001"`.
- R1-d: Given input `"ORDER123"`, when normalized, then result is `None`.
- R2-a: Given a known order `QB-1001` in `data/orders.json`, when looked up, then the result contains `order_id`, `customer_name`, `phone`, `area`, `note`, `status`, `placed_on`, `delivered_on`, `items`, `delivery_fee`, `total` with item fields `sku`, `name`, `category`, `qty`, `price`, `line_total`.
- R2-b: Given an unknown order ID `QB-9999`, when looked up, then result is `None`.
- R3-a: Given a stored phone number for an order, when the order is returned, then phone is masked to first 4 and last 2 digits (e.g. `0300-*****67`) and the full number is not present.
- R4-a: Given an order note containing personal data (phone/CNIC/email/card), when the order is returned, then the note has those values replaced with `[PHONE]`/`[CNIC]`/`[EMAIL]`/`[CARD]`.
- R5-a: Given text `"Call 0300-1234567 or +92 300 1234567"`, when masked, then both phone forms become `[PHONE]`.
- R5-b: Given text `"CNIC 12345-1234567-1 email a@b.com card 4111 1111 1111 1111"`, when masked, then output contains `[CNIC]`, `[EMAIL]`, `[CARD]`.
- R5-c: Given text containing `QB-1001` and `Rs 450`, when masked, then `QB-1001` and `450` remain unchanged.
- R6-a: Given query `"milk"` (any case), when searching products, then matching products are returned (case-insensitive) with `sku`, `name`, `category`, `price`, `in_stock`.
- R6-b: Given a query that matches many products, when searching, then at most 5 products are returned.
- R6-c: Given an empty query `""`, when searching, then result is an empty list.
- R7-a: Given an order whose status is not `delivered`, when checking refund eligibility, then result is not eligible with amount `0`.
- R8-a: Given a delivered order that does not contain SKU `XYZ-999`, when checking refund, then result is not eligible with amount `0`.
- R8-b: Given a delivered order containing SKU in different case, when checking refund with lower/upper case SKU, then SKU is accepted.
- R9-a: Given reason `"Wrong item"` (space/case variant), when checking refund, then reason is accepted as `wrong_item`.
- R9-b: Given reason `"late"`, when checking refund, then result is not eligible because reason is invalid.
- R10-a: Given a grocery item and reason `changed_mind`, when checking refund, then reason is allowed by category matrix.
- R10-b: Given a fresh item and reason `not_working`, when checking refund, then reason is refused by category matrix.
- R11-a: Given a fresh delivered order where today is 1 day after delivery day, when checking refund, then it is eligible (within 1-day limit).
- R11-b: Given a non-fresh delivered order where today is 8 days after delivery day, when checking refund, then it is not eligible (day 8 too late).
- R11-c: Given a non-fresh delivered order where today is 7 days after delivery day, when checking refund, then it is eligible (day 7 allowed).
- R12-a: Given an eligible item line with qty 2 and price 250, when checking/issuing refund, then amount is `500` and delivery fee is not included.
- R13-a: Given an item line already refunded once, when checking or issuing refund again for same order+SKU, then it is refused as already refunded.
- R14-a: Given a valid eligible refund request, when issuing refund, then result is `{"ok": True, "refund_id": "RF-0001", "amount": <int>}`.
- R14-b: Given an ineligible refund request, when issuing refund, then result is `{"ok": False, "error": ...}` and no refund number is consumed.
- R14-c: Given a request that was previously "checked" but state changed / invalid at issue time, when issuing refund, then `issue_refund` re-checks rules and refuses if ineligible.
- R15-a: Given summary `"Missing item"`, category `delivery_problem`, priority `high`, and existing order ID, when creating ticket, then result is `{"ok": True, "ticket_id": "T-0001"}`.
- R15-b: Given summary longer than 200 chars or empty, when creating ticket, then result is not ok with clear error.
- R15-c: Given an order ID that does not exist, when creating ticket, then result is not ok and no ticket is created.
- R16-a: Given category not in allowed set or priority not in allowed set, when creating ticket, then result is not ok.
- R17-a: Given two successful tickets created in the same store, when listing tickets, then IDs are `T-0001` and `T-0002` in order.
- R18-a: Given two separate Store instances, when creating tickets/refunds in one, then the other store's ticket/refund lists remain empty.

## 5. Edge cases
- Order ID normalization handles spaces, missing dash, missing `QB` prefix formatting variants, and leading `#`; malformed IDs return `None`.
- Phone masking must handle local and +92 formats with spaces/dashes.
- Card masking must handle 16 digits contiguous or grouped by spaces/dashes.
- Product search with empty/whitespace query returns no results (not all products).
- Refund check for unknown order or unknown SKU returns a clear ineligible result (`eligible=False`, `amount=0`).
- `issue_refund` must not increment refund counter on failed attempts.
- Ticket summary length is validated by character count (1-200).
- Store loaded with `today=None` uses `store_today()` (from config) for date-sensitive refund checks.

## 6. Not included
- No LangChain agent, no model calls, no CLI chat loop (Feature 2).
- No guardrail middleware, prompt leak blocking, or human-approval middleware wiring (Feature 3).
- No ticket triage command/model (`copilot/triage.py`) except respecting contract names in plan.
- No persistence after program exit; tickets/refunds are in-memory per Store instance.
- No real customer data.

## 7. Questions and client answers
| Question | Client's answer |
|---|---|
| What date is "today" for refund windows? | Use `STORE_TODAY` / default project date `2026-12-21` (TECH-REQUIREMENTS / brief). |
| Should delivery fee ever be refunded? | No (R12). |
| Can an ineligible issue_refund consume an RF number? | No (R14). |

## 8. Change log
- v1 (2026-12-18): first draft for Feature 1 (store, privacy, refund/ticket rules, contract-aligned names).
