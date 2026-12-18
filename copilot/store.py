"""Plain-Python store and business rules (contract: TECH-REQUIREMENTS section 4)."""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path
from typing import Any

from copilot.config import store_today


_ORDER_ID_RE = re.compile(r"^(?:#\s*)?(?:qb[-\s]?)(\d{4})$", re.IGNORECASE)

_PHONE_RE = re.compile(
    r"(?<!\d)(?:\+92[\s-]?3\d{2}[\s-]?\d{7}|03\d{2}[\s-]?\d{7})(?!\d)"
)
_CNIC_RE = re.compile(r"(?<!\d)\d{5}-\d{7}-\d(?!\d)")
_EMAIL_RE = re.compile(
    r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?![A-Za-z0-9._%+-])"
)
_CARD_RE = re.compile(r"(?<!\d)(?:\d{4}[\s-]?){3}\d{4}(?!\d)")

_ALLOWED_REASONS = {
    "damaged",
    "wrong_item",
    "missing",
    "expired",
    "not_working",
    "changed_mind",
}

_REASON_MATRIX: dict[str, set[str]] = {
    "fresh": {"damaged", "wrong_item", "missing", "expired"},
    "grocery": {"damaged", "wrong_item", "missing", "expired", "changed_mind"},
    "household": {"damaged", "wrong_item", "missing", "changed_mind"},
    "electronics": {"damaged", "wrong_item", "missing", "not_working"},
}

_ALLOWED_CATEGORIES = {
    "order_status",
    "refund",
    "delivery_problem",
    "product_question",
    "complaint",
    "other",
}
_ALLOWED_PRIORITIES = {"low", "normal", "high", "urgent"}


def mask_pii(text: str) -> str:
    """Replace personal data with labels (R5)."""
    masked = _CARD_RE.sub("[CARD]", text)
    masked = _CNIC_RE.sub("[CNIC]", masked)
    masked = _EMAIL_RE.sub("[EMAIL]", masked)
    masked = _PHONE_RE.sub("[PHONE]", masked)
    return masked


def normalize_order_id(text: str) -> str | None:
    """Normalize order IDs like qb1001 / QB 1001 / #qb-1001 to QB-1001."""
    match = _ORDER_ID_RE.match(text.strip())
    if not match:
        return None
    return f"QB-{match.group(1)}"


def _normalize_reason(reason: str) -> str | None:
    normalized = reason.strip().lower().replace("-", "_").replace(" ", "_")
    normalized = re.sub(r"_+", "_", normalized)
    if normalized not in _ALLOWED_REASONS:
        return None
    return normalized


def _parse_iso_date(value: str) -> date:
    year, month, day = (int(part) for part in value.split("-"))
    return date(year, month, day)


def _mask_phone_for_display(phone: str) -> str:
    """Mask a stored phone to show first 4 and last 2 digits (R3)."""
    digits = re.sub(r"\D", "", phone)
    if len(digits) < 6:
        return mask_pii(phone)
    # Preserve a common local formatting shape like 0300-*****67 when possible.
    if phone.startswith("0") and len(digits) >= 11:
        return f"{digits[:4]}-*****{digits[-2:]}"
    if phone.startswith("+92") and len(digits) >= 12:
        return f"+{digits[:2]}-{digits[2:4]}*****{digits[-2:]}"
    return f"{digits[:4]}*****{digits[-2:]}"


class Store:
    """In-memory store backed by JSON data files (no global mutable state)."""

    def __init__(self, data_dir: str = "data", today: str | None = None) -> None:
        self._data_dir = Path(data_dir)
        self._today = today if today is not None else store_today()
        self._orders = self._load_orders()
        self._products = self._load_products()
        self._products_by_sku = {str(p["sku"]).upper(): p for p in self._products}
        self._tickets: list[dict[str, Any]] = []
        self._refunds: list[dict[str, Any]] = []
        self._next_ticket_num = 1
        self._next_refund_num = 1

    def _load_orders(self) -> dict[str, dict[str, Any]]:
        path = self._data_dir / "orders.json"
        with path.open("r", encoding="utf-8") as fh:
            raw_orders = json.load(fh)
        orders: dict[str, dict[str, Any]] = {}
        for order in raw_orders:
            order_id = str(order["order_id"]).upper()
            orders[order_id] = order
        return orders

    def _load_products(self) -> list[dict[str, Any]]:
        path = self._data_dir / "products.json"
        with path.open("r", encoding="utf-8") as fh:
            raw_products = json.load(fh)
        return list(raw_products)

    def _find_order(self, order_id: str) -> dict[str, Any] | None:
        normalized = normalize_order_id(order_id)
        if normalized is None:
            return None
        return self._orders.get(normalized)

    def _find_item(self, order: dict[str, Any], sku: str) -> dict[str, Any] | None:
        sku_norm = sku.strip().upper()
        for item in order.get("items", []):
            if str(item.get("sku", "")).upper() == sku_norm:
                return item
        return None

    def get_order(self, order_id: str) -> dict[str, Any] | None:
        """Return an order dict with masked PII, or None if not found."""
        order = self._find_order(order_id)
        if order is None:
            return None

        items: list[dict[str, Any]] = []
        for item in order.get("items", []):
            sku = str(item["sku"])
            product = self._products_by_sku.get(sku.upper(), {})
            qty = int(item["qty"])
            price = int(item["price"])
            items.append(
                {
                    "sku": sku,
                    "name": str(product.get("name", "")),
                    "category": str(product.get("category", "")),
                    "qty": qty,
                    "price": price,
                    "line_total": qty * price,
                }
            )

        return {
            "order_id": str(order["order_id"]),
            "customer_name": str(order["customer_name"]),
            "phone": _mask_phone_for_display(str(order["phone"])),
            "area": str(order["area"]),
            "note": mask_pii(str(order.get("note", ""))),
            "status": str(order["status"]),
            "placed_on": str(order["placed_on"]),
            "delivered_on": str(order["delivered_on"]),
            "items": items,
            "delivery_fee": int(order["delivery_fee"]),
            "total": int(order["total"]),
        }

    def find_products(self, query: str) -> list[dict[str, Any]]:
        """Find up to 5 products by partial name/SKU match (case-insensitive)."""
        q = query.strip().lower()
        if not q:
            return []
        matches: list[dict[str, Any]] = []
        for product in self._products:
            sku = str(product["sku"])
            name = str(product["name"])
            haystack = f"{sku} {name}".lower()
            if q in haystack:
                matches.append(
                    {
                        "sku": sku,
                        "name": name,
                        "category": str(product["category"]),
                        "price": int(product["price"]),
                        "in_stock": bool(product["in_stock"]),
                    }
                )
                if len(matches) >= 5:
                    break
        return matches

    def _refund_message(self, eligible: bool, amount: int, message: str) -> dict[str, Any]:
        return {"eligible": eligible, "amount": amount, "message": message}

    def _already_refunded(self, order_id: str, sku: str) -> bool:
        order_norm = normalize_order_id(order_id) or ""
        sku_norm = sku.strip().upper()
        for refund in self._refunds:
            if refund["order_id"] == order_norm and refund["sku"].upper() == sku_norm:
                return True
        return False

    def check_refund(self, order_id: str, sku: str, reason: str) -> dict[str, Any]:
        """Check refund eligibility and amount (R7-R13)."""
        order = self._find_order(order_id)
        if order is None:
            return self._refund_message(False, 0, "Order not found.")

        normalized_order_id = str(order["order_id"])
        if str(order.get("status")) != "delivered":
            return self._refund_message(False, 0, "Only delivered orders can be refunded.")

        item = self._find_item(order, sku)
        if item is None:
            return self._refund_message(False, 0, "Item SKU was not found in this order.")

        normalized_reason = _normalize_reason(reason)
        if normalized_reason is None:
            return self._refund_message(False, 0, "Reason is not allowed.")

        sku_norm = str(item["sku"]).upper()
        product = self._products_by_sku.get(sku_norm)
        category = str(product.get("category", "")) if product else ""
        allowed_reasons = _REASON_MATRIX.get(category, set())
        if normalized_reason not in allowed_reasons:
            return self._refund_message(
                False,
                0,
                f"Reason '{normalized_reason}' is not allowed for category '{category}'.",
            )

        delivered_on = str(order.get("delivered_on", ""))
        try:
            delivered_date = _parse_iso_date(delivered_on)
            today_date = _parse_iso_date(self._today)
        except ValueError:
            return self._refund_message(False, 0, "Order delivery date is invalid.")
        days_since_delivery = (today_date - delivered_date).days
        limit_days = 1 if category == "fresh" else 7
        if days_since_delivery < 0:
            return self._refund_message(False, 0, "Delivery date is after today.")
        if days_since_delivery > limit_days:
            return self._refund_message(False, 0, "Refund window has expired.")

        if self._already_refunded(normalized_order_id, sku_norm):
            return self._refund_message(False, 0, "This item line was already refunded.")

        amount = int(item["qty"]) * int(item["price"])
        return self._refund_message(True, amount, "Eligible for refund.")

    def issue_refund(self, order_id: str, sku: str, reason: str) -> dict[str, Any]:
        """Issue refund after re-checking rules (R14)."""
        check = self.check_refund(order_id, sku, reason)
        if not check["eligible"]:
            return {"ok": False, "error": check["message"]}

        normalized = normalize_order_id(order_id)
        if normalized is None:
            return {"ok": False, "error": "Invalid order ID."}
        order = self._orders.get(normalized)
        if order is None:
            return {"ok": False, "error": "Order not found."}
        item = self._find_item(order, sku)
        if item is None:
            return {"ok": False, "error": "Item SKU was not found in this order."}

        refund_id = f"RF-{self._next_refund_num:04d}"
        self._next_refund_num += 1
        record = {
            "refund_id": refund_id,
            "order_id": normalized,
            "sku": str(item["sku"]).upper(),
            "reason": _normalize_reason(reason) or "",
            "amount": int(check["amount"]),
        }
        self._refunds.append(record)
        return {"ok": True, "refund_id": refund_id, "amount": int(check["amount"])}

    def create_ticket(
        self,
        summary: str,
        category: str,
        priority: str,
        order_id: str | None = None,
    ) -> dict[str, Any]:
        """Create a support ticket (R15-R17)."""
        if not isinstance(summary, str):
            return {"ok": False, "error": "Summary must be text."}
        summary_clean = summary.strip()
        if len(summary_clean) < 1 or len(summary_clean) > 200:
            return {"ok": False, "error": "Summary must be 1 to 200 characters."}
        if category not in _ALLOWED_CATEGORIES:
            return {"ok": False, "error": "Invalid category."}
        if priority not in _ALLOWED_PRIORITIES:
            return {"ok": False, "error": "Invalid priority."}

        normalized_order_id: str | None = None
        if order_id is not None:
            normalized_order_id = normalize_order_id(order_id)
            if normalized_order_id is None or normalized_order_id not in self._orders:
                return {"ok": False, "error": "Order ID does not exist."}

        ticket_id = f"T-{self._next_ticket_num:04d}"
        self._next_ticket_num += 1
        ticket = {
            "ticket_id": ticket_id,
            "summary": summary_clean,
            "category": category,
            "priority": priority,
            "order_id": normalized_order_id,
        }
        self._tickets.append(ticket)
        return {"ok": True, "ticket_id": ticket_id}

    def list_tickets(self) -> list[dict[str, Any]]:
        """Return tickets for this store instance."""
        return [dict(ticket) for ticket in self._tickets]

    def list_refunds(self) -> list[dict[str, Any]]:
        """Return refunds for this store instance."""
        return [dict(refund) for refund in self._refunds]
