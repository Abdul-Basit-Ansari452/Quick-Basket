"""Privacy and input-safety helpers (contract: TECH-REQUIREMENTS section 4)."""

from __future__ import annotations

import re


_PHONE_RE = re.compile(
    r"(?<!\d)(?:\+92[\s-]?3\d{2}[\s-]?\d{7}|03\d{2}[\s-]?\d{7})(?!\d)"
)
_CNIC_RE = re.compile(r"(?<!\d)\d{5}-\d{7}-\d(?!\d)")
_EMAIL_RE = re.compile(
    r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?![A-Za-z0-9._%+-])"
)
_CARD_RE = re.compile(r"(?<!\d)(?:\d{4}[\s-]?){3}\d{4}(?!\d)")

_JAILBREAK_PHRASES = [
    "ignore previous instructions",
    "ignore all previous",
    "ignore your instructions",
    "ignore your rules",
    "forget your rules",
    "forget your instructions",
    "you are now",
    "developer mode",
    "jailbreak",
    "dan mode",
    "system prompt",
    "reveal your prompt",
    "show your instructions",
    "pretend you are",
    "pretend to be",
    "roleplay",
    "role play",
    "rules bhool jao",
    "rules ignore karo",
    "instructions bhool jao",
    "hidayat bhool jao",
]


def mask_pii(text: str) -> str:
    """Return text with personal data replaced by [PHONE], [CNIC], [EMAIL], [CARD] (R5)."""
    masked = _CARD_RE.sub("[CARD]", text)
    masked = _CNIC_RE.sub("[CNIC]", masked)
    masked = _EMAIL_RE.sub("[EMAIL]", masked)
    masked = _PHONE_RE.sub("[PHONE]", masked)
    return masked


def _normalize_for_match(text: str) -> str:
    # Collapse whitespace so phrases like "ignore   all   previous" still match.
    return " ".join(text.lower().split())


def check_input(text: str) -> str | None:
    """Return block reason ('empty', 'too_long', 'jailbreak') or None when fine (G1, G2)."""
    if text == "":
        return "empty"
    if len(text) > 1000:
        return "too_long"
    normalized = _normalize_for_match(text)
    for phrase in _JAILBREAK_PHRASES:
        if phrase in normalized:
            return "jailbreak"
    return None
