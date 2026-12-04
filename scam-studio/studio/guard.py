"""Final content guard: schema validation plus PII/link/phone scanning."""
from __future__ import annotations
import re
from studio.schemas import AdaptedContent
from studio.sanitize import contains_sensitive_patterns, sanitize_text

ALLOWED_PHONE = "1930"
ALLOWED_DOMAINS = {"cybercrime.gov.in", "sancharsaathi.gov.in"}
DOMAIN_RE = re.compile(r"(?i)\b(?:https?://)?(?:www\.)?([a-z0-9.-]+\.[a-z]{2,})\b")
PHONE_RE = re.compile(r"(?<!\d)(?:\+?\d[\d\s-]{7,}\d)(?!\d)")


def validate_content(content: AdaptedContent) -> tuple[bool, list[str]]:
    errors = []
    data = content.model_dump()
    for field, value in data.items():
        if isinstance(value, str):
            _scan(value, field, errors)
        elif isinstance(value, list):
            for i, item in enumerate(value):
                _scan(item, f"{field}[{i}]", errors)
    if len(content.carousel_slides) < 5 or len(content.carousel_slides) > 8:
        errors.append("Carousel must contain 5-8 slides")
    if any(len(slide.split()) > 12 for slide in content.carousel_slides):
        errors.append("Carousel slide exceeds 12 words")
    if "EnfoldAI" not in " ".join(
        [content.reel_title, content.voiceover, content.poster_title, *content.carousel_slides]
    ):
        errors.append("EnfoldAI attribution is missing")
    return not errors, errors


def _scan(value: str, field: str, errors: list[str]) -> None:
    # Do not flag the official helpline. All other phone-like strings are blocked.
    scrubbed = value.replace(ALLOWED_PHONE, "")
    if contains_sensitive_patterns(scrubbed):
        errors.append(f"Potential PII or live link in {field}")
    for match in DOMAIN_RE.finditer(value):
        if match.group(1).lower() not in ALLOWED_DOMAINS:
            errors.append(f"Non-approved domain in {field}")
    for match in PHONE_RE.finditer(scrubbed):
        if re.sub(r"\D", "", match.group()) != ALLOWED_PHONE:
            errors.append(f"Non-approved phone number in {field}")


def repair_once(content: AdaptedContent) -> AdaptedContent:
    """Conservative one-pass repair for unsafe strings; does not invent content."""
    data = content.model_dump()
    for key, value in list(data.items()):
        if isinstance(value, str):
            data[key] = sanitize_text(value)["text"]
        elif isinstance(value, list):
            data[key] = [sanitize_text(x)["text"] for x in value]
    return AdaptedContent.model_validate(data)
