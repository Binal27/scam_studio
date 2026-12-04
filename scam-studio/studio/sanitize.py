
"""Privacy-first text sanitization. Runs locally before external API calls."""
from __future__ import annotations

import re
from typing import Any

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    # UPI IDs before generic email detection
    ("UPI_ID", re.compile(
        r"(?i)(?<![\w.-])[a-z0-9._-]{2,}@[a-z][a-z0-9.-]{1,}(?![\w.-])"
    )),
    ("EMAIL", re.compile(
        r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"
    )),
    ("AADHAAR", re.compile(
        r"(?<!\d)(?:\d{4}[\s-]?\d{4}[\s-]?\d{4})(?!\d)"
    )),
    ("PHONE", re.compile(
        r"(?<!\w)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\w)"
    )),
    ("ACCOUNT_NUMBER", re.compile(
        r"(?i)\b(?:account|a/c|acct)(?:\s*(?:no\.?|number|#))?\s*[:\-]?\s*\d{9,18}\b"
    )),
    ("CARD_NUMBER", re.compile(
        r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"
    )),
]

NAME_PATTERNS = [
    re.compile(
        r"(?i)\b(?:name|customer name|beneficiary|account holder)"
        r"\s*[:\-]\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})"
    ),
    re.compile(
        r"(?i)\b(?:mr\.?|mrs\.?|ms\.?|shri|smt\.?)\s+"
        r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})"
    ),
]

URL_PATTERN = re.compile(
    r"(?i)\b(?:https?://|www\.)[^\s<>()]+"
)

BARE_DOMAIN_PATTERN = re.compile(
    r"(?i)\b(?:[a-z0-9-]+\.)+(?:com|in|net|org|co|gov|info|biz)\b"
)


def sanitize_text(text: str, *, redact_names: bool = True) -> dict[str, Any]:
    safe_text = str(text or "")
    redactions: list[dict[str, str]] = []

    def replace_match(match: re.Match[str], label: str) -> str:
        redactions.append({"type": label})
        return f"[{label} REDACTED]"

    if redact_names:
        for pattern in NAME_PATTERNS:
            safe_text = pattern.sub(
                lambda m: replace_match(m, "PERSON_NAME"), safe_text
            )

    for label, pattern in PATTERNS:
        safe_text = pattern.sub(
            lambda m, tag=label: replace_match(m, tag), safe_text
        )

    safe_text = URL_PATTERN.sub(
        lambda m: replace_match(m, "LINK"), safe_text
    )
    safe_text = BARE_DOMAIN_PATTERN.sub(
        lambda m: replace_match(m, "LINK"), safe_text
    )

    return {"text": safe_text, "redactions": redactions}


def contains_sensitive_patterns(text: str) -> bool:
    value = text or ""

    for _, pattern in PATTERNS:
        if pattern.search(value):
            return True

    if URL_PATTERN.search(value) or BARE_DOMAIN_PATTERN.search(value):
        return True

    for pattern in NAME_PATTERNS:
        if pattern.search(value):
            return True

    return False
