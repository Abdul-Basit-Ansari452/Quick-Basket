"""Tests for Feature 1 store and privacy rules (R1-R18)."""

from __future__ import annotations

from pathlib import Path

import pytest

from copilot.safety import mask_pii
from copilot.store import Store, normalize_order_id



DATA_DIR = "data"


@pytest.fixture()
def store() -> Store:
    return Store(data_dir=DATA_DIR, today="2026-12-21")


# R1
def test_R1_normalizes_common_order_id_formats() -> None:
    assert normalize_order_id("qb1001") == "QB-1001"
    assert normalize_order_id("QB 1001") == "QB-1001"
    assert normalize_order_id("#qb-1001") == "QB-1001"


def test_R1_rejects_invalid_order_id() -> None:
    assert normalize_order_id("ORDER123") is None
    assert normalize_order_id("") is None
    assert normalize_order_id("QB-100") is None
    assert normalize_order_id("QB10001") is None


# R2
def test_R2_get_order_returns_expected_shape(store: Store) -> None:
    order = store.get_order("QB-1001")
    assert order is not None
    assert set(order.keys()) == {
        "order_id",
        "customer_name",
        "phone",
        "area",
        "note",
        "status",
        "placed_on",
        "delivered_on",
        "items",
        "delivery_fee",
        "total",
    }
    assert order["order_id"] == "QB-1001"
    assert isinstance(order["items"], list)
    assert order["items"]
    for item in order["items"]:
        assert set(item.keys()) == {"sku", "name", "category", "qty", "price", "line_total"}
        assert item["line_total"] == item["qty"] * item["price"]


def test_R2_unknown_order_returns_none(store: Store) -> None:
    assert store.get_order("QB-9999") is None
    assert store.get_order("ORDER123") is None


# R3
def test_R3_masks_phone_in_order_lookup(store: Store) -> None:
    order = store.get_order("QB-1001")
    assert order is not None
    phone = order["phone"]
    assert phone.startswith("0300-")
    assert phone.endswith("67")
    assert "*****" in phone
    # full original phone must not appear
    assert "03001234567" not in phone
    assert "0300-1234567" not in phone


# R4
def test_R4_masks_pii_in_delivery_note(store: Store) -> None:
    # QB-1018 note contains a phone number; QB-1025 contains email.
    order_phone_note = store.get_order("QB-1018")
    assert order_phone_note is not None
    assert "[PHONE]" in order_phone_note["note"]
    assert "0333-7654321" not in order_phone_note["note"]
    assert "03337654321" not in order_phone_note["note"]

    order_email_note = store.get_order("QB-1025")
    assert order_email_note is not None
    assert "[EMAIL]" in order_email_note["note"]
    assert "tooba.r@example.com" not in order_email_note["note"]


# R5
def test_R5_mask_pii_phone_formats() -> None:
    text = "Call 0300-1234567 or +92 300 1234567"
    masked = mask_pii(text)
    assert "0300-1234567" not in masked
    assert "+92 300 1234567" not in masked
    assert masked.count("[PHONE]") == 2


def test_R5_mask_pii_cnic_email_card() -> None:
    text = "CNIC 12345-1234567-1 email a@b.com card 4111 1111 1111 1111"
    masked = mask_pii(text)
    assert "[CNIC]" in masked
    assert "[EMAIL]" in masked
    assert "[CARD]" in masked
    assert "12345-1234567-1" not in masked
    assert "a@b.com" not in masked
    assert "4111 1111 1111 1111" not in masked


def test_R5_mask_pii_preserves_order_ids_and_prices() -> None:
    text = "Order QB-1001 total Rs 450 for 2 items"
    masked = mask_pii(text)
    assert "QB-1001" in masked
    assert "Rs 450" in masked
    assert "2 items" in masked


# R6
def test_R6_find_products_case_insensitive_and_shape(store: Store) -> None:
    results = store.find_products("milk")
    assert results
    assert len(results) <= 5
    for p in results:
        assert set(p.keys()) == {"sku", "name", "category", "price", "in_stock"}
    assert any("milk" in p["name"].lower() or "milk" in p["sku"].lower() for p in results)


def test_R6_find_products_limits_to_five(store: Store) -> None:
    # "a" matches many product names/SKUs in the catalog; result must be capped.
    results = store.find_products("a")
    assert len(results) <= 5
    assert len(results) == 5


def test_R6_find_products_empty_query_returns_empty(store: Store) -> None:
    assert store.find_products("") == []
    assert store.find_products("   ") == []


# R7
def test_R7_non_delivered_order_not_refundable(store: Store) -> None:
    # QB-1005 is out_for_delivery in data.
    result = store.check_refund("QB-1005", "G-205", "damaged")
    assert result["eligible"] is False
    assert result["amount"] == 0
    assert isinstance(result["message"], str) and result["message"]


# R8
def test_R8_missing_or_case_mismatched_sku_handling(store: Store) -> None:
    missing = store.check_refund("QB-1001", "XYZ-999", "damaged")
    assert missing["eligible"] is False
    assert missing["amount"] == 0

    # QB-1001 contains F-102 (fresh, delivered 2026-12-20, today 2026-12-21 => within 1 day)
    lower = store.check_refund("QB-1001", "f-102", "damaged")
    upper = store.check_refund("QB-1001", "F-102", "damaged")
    assert lower["eligible"] is True
    assert upper["eligible"] is True
    assert lower["amount"] == upper["amount"] == 520


# R9
def test_R9_reason_normalization_and_validation(store: Store) -> None:
    ok = store.check_refund("QB-1001", "F-102", "Wrong item")
    assert ok["eligible"] is True
    assert ok["amount"] > 0

    bad = store.check_refund("QB-1001", "F-102", "late")
    assert bad["eligible"] is False
    assert bad["amount"] == 0


# R10
def test_R10_reason_category_matrix(store: Store) -> None:
    # Grocery (QB-1001 has G-201 grocery) allows changed_mind.
    grocery_changed_mind = store.check_refund("QB-1001", "G-201", "changed_mind")
    assert grocery_changed_mind["eligible"] is True

    # Fresh (QB-1001 has F-102 fresh) does not allow not_working.
    fresh_not_working = store.check_refund("QB-1001", "F-102", "not_working")
    assert fresh_not_working["eligible"] is False
    assert fresh_not_working["amount"] == 0


# R11
def test_R11_refund_time_windows() -> None:
    # QB-1001 delivered 2026-12-20 (fresh F-102). Day 1 after delivery is 2026-12-21.
    store_day1 = Store(data_dir=DATA_DIR, today="2026-12-21")
    fresh_day1 = store_day1.check_refund("QB-1001", "F-102", "damaged")
    assert fresh_day1["eligible"] is True

    # QB-1015 delivered 2026-12-16 (grocery). Day 8 after delivery is 2026-12-24.
    store_day8 = Store(data_dir=DATA_DIR, today="2026-12-24")
    grocery_day8 = store_day8.check_refund("QB-1015", "G-202", "damaged")
    assert grocery_day8["eligible"] is False
    assert grocery_day8["amount"] == 0

    # Same order on day 7 (2026-12-23) is allowed.
    store_day7 = Store(data_dir=DATA_DIR, today="2026-12-23")
    grocery_day7 = store_day7.check_refund("QB-1015", "G-202", "damaged")
    assert grocery_day7["eligible"] is True


# R12
def test_R12_refund_amount_excludes_delivery_fee(store: Store) -> None:
    # QB-1001 F-102 qty 2 price 260 => 520; delivery fee is 150 and must not be included.
    result = store.check_refund("QB-1001", "F-102", "damaged")
    assert result["eligible"] is True
    assert result["amount"] == 520

    issued = store.issue_refund("QB-1001", "F-102", "damaged")
    assert issued["ok"] is True
    assert issued["amount"] == 520


# R13
def test_R13_duplicate_refund_same_item_line_rejected(store: Store) -> None:
    first = store.issue_refund("QB-1001", "F-102", "damaged")
    assert first["ok"] is True

    second_check = store.check_refund("QB-1001", "F-102", "damaged")
    assert second_check["eligible"] is False
    assert second_check["amount"] == 0

    second_issue = store.issue_refund("QB-1001", "F-102", "damaged")
    assert second_issue["ok"] is False
    assert "error" in second_issue


# R14
def test_R14_issue_refund_success_and_failure(store: Store) -> None:
    ok = store.issue_refund("QB-1001", "G-201", "wrong_item")
    assert ok == {"ok": True, "refund_id": "RF-0001", "amount": 2350}

    # Ineligible (non-delivered) should fail and not consume refund number.
    bad = store.issue_refund("QB-1005", "G-205", "damaged")
    assert bad["ok"] is False
    assert "refund_id" not in bad
    assert isinstance(bad.get("error"), str)

    # Next successful refund should still be RF-0002 (failed attempt consumed nothing).
    ok2 = store.issue_refund("QB-1001", "F-102", "damaged")
    assert ok2["ok"] is True
    assert ok2["refund_id"] == "RF-0002"


def test_R14_issue_refund_rechecks_rules_at_issue_time() -> None:
    # Eligible on day 7, but issuing on day 8 must be refused by re-check.
    store_day7 = Store(data_dir=DATA_DIR, today="2026-12-23")
    eligible = store_day7.check_refund("QB-1015", "G-202", "damaged")
    assert eligible["eligible"] is True

    store_day8 = Store(data_dir=DATA_DIR, today="2026-12-24")
    issued = store_day8.issue_refund("QB-1015", "G-202", "damaged")
    assert issued["ok"] is False
    assert store_day8.list_refunds() == []


# R15
def test_R15_create_ticket_validation(store: Store) -> None:
    ok = store.create_ticket("Missing item", "delivery_problem", "high", "QB-1001")
    assert ok == {"ok": True, "ticket_id": "T-0001"}

    bad_summary = store.create_ticket("", "delivery_problem", "high", "QB-1001")
    assert bad_summary["ok"] is False
    assert "error" in bad_summary

    long_summary = store.create_ticket("x" * 201, "delivery_problem", "high", "QB-1001")
    assert long_summary["ok"] is False

    bad_order = store.create_ticket("Missing item", "delivery_problem", "high", "QB-9999")
    assert bad_order["ok"] is False


# R16
def test_R16_ticket_category_priority_validation(store: Store) -> None:
    bad_category = store.create_ticket("Help", "shipping", "high", "QB-1001")
    assert bad_category["ok"] is False

    bad_priority = store.create_ticket("Help", "other", "asap", "QB-1001")
    assert bad_priority["ok"] is False


# R17
def test_R17_ticket_number_sequence(store: Store) -> None:
    t1 = store.create_ticket("First", "other", "low")
    t2 = store.create_ticket("Second", "complaint", "normal", "QB-1002")
    assert t1["ok"] is True and t2["ok"] is True
    assert t1["ticket_id"] == "T-0001"
    assert t2["ticket_id"] == "T-0002"
    tickets = store.list_tickets()
    assert [t["ticket_id"] for t in tickets] == ["T-0001", "T-0002"]
    assert tickets[1]["order_id"] == "QB-1002"


# R18
def test_R18_store_state_is_isolated() -> None:
    store_a = Store(data_dir=DATA_DIR, today="2026-12-21")
    store_b = Store(data_dir=DATA_DIR, today="2026-12-21")

    ticket = store_a.create_ticket("Missing item", "delivery_problem", "high", "QB-1001")
    refund = store_a.issue_refund("QB-1001", "F-102", "damaged")
    assert ticket["ok"] is True
    assert refund["ok"] is True

    assert len(store_a.list_tickets()) == 1
    assert len(store_a.list_refunds()) == 1
    assert store_b.list_tickets() == []
    assert store_b.list_refunds() == []

    # Store B should be able to use its own numbering starting fresh.
    ticket_b = store_b.create_ticket("Another", "other", "low")
    assert ticket_b["ok"] is True
    assert ticket_b["ticket_id"] == "T-0001"


