"""Product pages metadata rules for all languages."""

from __future__ import annotations

from audit.language import base_entity_id, normalize_text
from audit.models import Issue, make_issue
from audit.row_utils import get_field
from audit.rules.general_all_langs import _audit_message_language
from audit.rules.primary_en import _audit_message, _audit_name, _audit_product_tags

PRODUCT_LINE_FIELDS = ("taxonomy-product-line",)


def _audit_product_line(row: dict[str, str]) -> list[Issue]:
    product_line = normalize_text(get_field(row, *PRODUCT_LINE_FIELDS))
    if product_line:
        return []
    return [
        make_issue(
            row,
            PRODUCT_LINE_FIELDS[0],
            "error",
            "missing_product_line",
            "Product pages require a taxonomy-product-line value.",
        )
    ]


def audit_row_product_pages_all_langs(
    row: dict[str, str],
    reference_index: dict[str, dict[str, dict[str, str]]],
) -> list[Issue]:
    entity_id = get_field(row, "id", "ID")
    base = base_entity_id(entity_id) if entity_id else ""
    english_row = reference_index.get(base, {}).get("en", {})
    english_message = normalize_text(get_field(english_row, "message", "Message"))

    issues: list[Issue] = []
    issues.extend(_audit_name(row))
    # Exact match is an error; near-identical uses similarity ratio (default 0.80)
    # so shared product names in real descriptions do not false-positive.
    issues.extend(_audit_message(row, repeat_mode="near_identical"))
    issues.extend(_audit_message_language(row, english_message))
    issues.extend(_audit_product_tags(row))
    issues.extend(_audit_product_line(row))
    return issues
