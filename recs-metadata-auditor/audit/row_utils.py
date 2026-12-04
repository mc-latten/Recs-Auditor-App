"""Shared helpers for reading audit CSV rows."""

from __future__ import annotations

import re
from difflib import SequenceMatcher

from audit.language import normalize_text

TRADEMARK_RE = re.compile(r"(?:\u00ae|\u2122|\u00a9|®|™|©)")

PRODUCT_TAG_PREFIX = "taxonomy-product"
TOPIC_TAG_PREFIX = "taxonomy-topic"
PRIMARY_PRODUCT_FIELDS = ("taxonomy-product-primary",)
PRIMARY_TOPIC_FIELDS = ("taxonomy-topic-primary",)

# Product-page descriptions that share only a product name score ~0.35-0.55.
# Title + punctuation/"overview" scores ~0.80+. Start here; tune as needed.
NEAR_IDENTICAL_TITLE_MESSAGE_RATIO = 0.80


def get_field(row: dict[str, str], *names: str) -> str:
    lowered = {key.lower(): value for key, value in row.items()}
    for name in names:
        if name.lower() in lowered:
            return lowered[name.lower()] or ""
    return ""


def get_content_type(row: dict[str, str]) -> str:
    raw = get_field(
        row,
        "category",
        "Category",
        "recommendationsGroup",
        "recommendationsgroup",
        "recommendations_group",
    ).strip()
    if not raw:
        return ""
    normalized = raw.lower().replace(" ", "_")
    if normalized in {"certification", "certifications"}:
        return "certification"
    return normalized


def get_display_category(row: dict[str, str]) -> str:
    return get_field(
        row,
        "category",
        "Category",
        "recommendationsGroup",
        "recommendationsgroup",
        "recommendations_group",
    )


def collect_tag_values(row: dict[str, str], prefix: str) -> list[str]:
    prefix_lower = prefix.lower()
    values: list[str] = []
    for key, raw in row.items():
        key_lower = key.lower()
        if key_lower == prefix_lower or key_lower.startswith(f"{prefix_lower}."):
            value = normalize_text(raw)
            if value:
                values.append(value)
    return values


def get_primary_tag_value(row: dict[str, str], field_names: tuple[str, ...]) -> str:
    for name in field_names:
        value = normalize_text(get_field(row, name))
        if value:
            return value
    return ""


def message_repeats_title(name: str, message: str) -> bool:
    if not name or not message or name == message:
        return False
    if len(name) < 12:
        return False
    if message.startswith(name):
        return True
    return name.lower() in message.lower()


def title_message_similarity(name: str, message: str) -> float:
    if not name or not message:
        return 0.0
    return SequenceMatcher(None, name.lower(), message.lower()).ratio()


def message_nearly_identical_to_title(
    name: str,
    message: str,
    threshold: float = NEAR_IDENTICAL_TITLE_MESSAGE_RATIO,
) -> bool:
    """True when title and description are nearly the same text (not just shared product name)."""
    if not name or not message or name == message:
        return False
    return title_message_similarity(name, message) >= threshold
