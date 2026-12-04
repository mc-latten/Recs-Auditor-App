"""Shared rule labels and colors for UI chips and Excel highlighting."""

from __future__ import annotations

DEFAULT_ERROR_COLOR = "FFEAEA"
DEFAULT_WARNING_COLOR = "FFF6DF"

RULE_STYLES: dict[str, dict[str, str]] = {
    "invalid_content_type": {
        "label": "Wrong content type",
        "severity": "error",
        "color": "#fde2e2",
        "excel": "FDE2E2",
    },
    "wrong_language_for_profile": {
        "label": "Wrong language for profile",
        "severity": "error",
        "color": "#f9dede",
        "excel": "F9DEDE",
    },
    "missing_name": {
        "label": "Missing name",
        "severity": "error",
        "color": "#ffd6d6",
        "excel": "FFD6D6",
    },
    "name_over_60_chars": {
        "label": "Name over 60 chars",
        "severity": "warning",
        "color": "#fff1cc",
        "excel": "FFF1CC",
    },
    "name_contains_trademark": {
        "label": "Title has trademark symbol",
        "severity": "error",
        "color": "#ffc9c9",
        "excel": "FFC9C9",
    },
    "missing_message": {
        "label": "Missing message",
        "severity": "error",
        "color": "#ffc9c9",
        "excel": "FFC9C9",
    },
    "message_matches_name": {
        "label": "Message matches name",
        "severity": "error",
        "color": "#ffbcbc",
        "excel": "FFBCBC",
    },
    "message_repeats_title": {
        "label": "Message repeats title",
        "severity": "warning",
        "color": "#fff6df",
        "excel": "FFF6DF",
    },
    "message_nearly_identical_to_title": {
        "label": "Message nearly identical to title",
        "severity": "warning",
        "color": "#fff3d1",
        "excel": "FFF3D1",
    },
    "message_not_translated": {
        "label": "Message not translated",
        "severity": "error",
        "color": "#f8cfcf",
        "excel": "F8CFCF",
    },
    "message_wrong_language": {
        "label": "Message wrong language",
        "severity": "error",
        "color": "#f1c2c2",
        "excel": "F1C2C2",
    },
    "missing_product_tags": {
        "label": "Missing product tags",
        "severity": "error",
        "color": "#f5c6c6",
        "excel": "F5C6C6",
    },
    "too_many_product_tags": {
        "label": "Too many product tags",
        "severity": "error",
        "color": "#efbcbc",
        "excel": "EFBCBC",
    },
    "missing_primary_product_tag": {
        "label": "Missing primary product tag",
        "severity": "warning",
        "color": "#fff6df",
        "excel": "FFF6DF",
    },
    "missing_product_line": {
        "label": "Missing product line",
        "severity": "error",
        "color": "#f2b8b8",
        "excel": "F2B8B8",
    },
    "missing_topic_tags": {
        "label": "Missing topic tags",
        "severity": "error",
        "color": "#f5c6c6",
        "excel": "F5C6C6",
    },
    "too_many_topic_tags": {
        "label": "Too many topic tags",
        "severity": "error",
        "color": "#efbcbc",
        "excel": "EFBCBC",
    },
    "missing_primary_topic_tag": {
        "label": "Missing primary topic tag",
        "severity": "warning",
        "color": "#fff6df",
        "excel": "FFF6DF",
    },
    "cert_title_not_translated": {
        "label": "Title not translated",
        "severity": "error",
        "color": "#e8b4b4",
        "excel": "E8B4B4",
    },
    "cert_title_not_french": {
        "label": "Title not French",
        "severity": "error",
        "color": "#ddb0b0",
        "excel": "DDB0B0",
    },
    "cert_title_not_chinese": {
        "label": "Title not Chinese",
        "severity": "error",
        "color": "#d2a7a7",
        "excel": "D2A7A7",
    },
    "ja_cert_title_not_japanese": {
        "label": "JA title not Japanese",
        "severity": "error",
        "color": "#c79d9d",
        "excel": "C79D9D",
    },
    "ja_dash_title_pattern": {
        "label": "JA dash title pattern",
        "severity": "error",
        "color": "#bc9393",
        "excel": "BC9393",
    },
    "ja_course_plus_exam_title": {
        "label": "JA course + exam title",
        "severity": "error",
        "color": "#b18989",
        "excel": "B18989",
    },
    "message_over_160_chars": {
        "label": "Message over 160 chars",
        "severity": "warning",
        "color": "#fff1cc",
        "excel": "FFF1CC",
    },
}

FIELD_COLUMN_ALIASES: dict[str, tuple[str, ...]] = {
    "name": ("name", "Name"),
    "message": ("message", "Message"),
    "language": ("language", "Language"),
    "category": ("category", "Category", "recommendationsGroup", "recommendations_group"),
    "recommendationsgroup": ("recommendationsGroup", "category", "Category", "recommendations_group"),
    "taxonomy-product": ("taxonomy-product", "taxonomy-product.0", "taxonomy-product.1", "taxonomy-product.2", "taxonomy-product.3"),
    "taxonomy-product-primary": ("taxonomy-product-primary",),
    "taxonomy-product-line": ("taxonomy-product-line",),
    "taxonomy-topic": ("taxonomy-topic", "taxonomy-topic.0", "taxonomy-topic.1", "taxonomy-topic.2", "taxonomy-topic.3", "taxonomy-topic.4"),
    "taxonomy-topic-primary": ("taxonomy-topic-primary",),
}


def get_rule_style(rule: str) -> dict[str, str]:
    if rule in RULE_STYLES:
        return RULE_STYLES[rule]
    return {
        "label": rule.replace("_", " "),
        "severity": "error",
        "color": "#ffeaea",
        "excel": DEFAULT_ERROR_COLOR,
    }


def rule_styles_for_api(issue_counts: dict[str, int]) -> list[dict[str, str | int]]:
    styles: list[dict[str, str | int]] = []
    for rule in sorted(issue_counts, key=lambda key: (-issue_counts[key], key)):
        meta = get_rule_style(rule)
        styles.append(
            {
                "rule": rule,
                "label": meta["label"],
                "severity": meta["severity"],
                "color": meta["color"],
                "count": issue_counts[rule],
            }
        )
    return styles
