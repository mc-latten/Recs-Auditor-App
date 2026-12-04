"""Primary English metadata requirements (all content types)."""

from __future__ import annotations

from audit.models import Issue, make_issue
from audit.language import normalize_lang, normalize_text
from audit.row_utils import (
    PRIMARY_PRODUCT_FIELDS,
    PRIMARY_TOPIC_FIELDS,
    PRODUCT_TAG_PREFIX,
    TOPIC_TAG_PREFIX,
    TRADEMARK_RE,
    collect_tag_values,
    get_field,
    get_primary_tag_value,
    message_nearly_identical_to_title,
    message_repeats_title,
)


def audit_row_general_en(row: dict[str, str]) -> list[Issue]:
    lang = normalize_lang(get_field(row, "language", "Language"))
    if lang != "en":
        return [
            make_issue(
                row,
                "language",
                "error",
                "wrong_language_for_profile",
                f"General EN audit expects English rows; found language '{lang}'.",
                get_field(row, "language", "Language"),
            )
        ]

    issues: list[Issue] = []
    issues.extend(_audit_name(row))
    issues.extend(_audit_message(row))
    issues.extend(_audit_product_tags(row))
    issues.extend(_audit_topic_tags(row))
    return issues


def _audit_name(row: dict[str, str]) -> list[Issue]:
    issues: list[Issue] = []
    name = normalize_text(get_field(row, "name", "Name"))

    if not name:
        issues.append(
            make_issue(row, "name", "error", "missing_name", "Name/metatitle is missing.")
        )
        return issues

    if len(name) > 60:
        issues.append(
            make_issue(
                row,
                "name",
                "warning",
                "name_over_60_chars",
                f"Name is {len(name)} characters; target length is 50-60.",
                name,
            )
        )

    if TRADEMARK_RE.search(name):
        issues.append(
            make_issue(
                row,
                "name",
                "error",
                "name_contains_trademark",
                "Meta title should not include trademark symbols (®, ™, ©).",
                name,
            )
        )

    return issues


def _audit_message(
    row: dict[str, str],
    *,
    repeat_mode: str = "substring",
) -> list[Issue]:
    """Audit meta description.

    repeat_mode:
      - "substring": legacy General EN / General all-langs check
      - "near_identical": product-pages similarity threshold check
      - "off": skip overlap checks (exact title==description still flagged)
    """
    issues: list[Issue] = []
    message = normalize_text(get_field(row, "message", "Message"))
    name = normalize_text(get_field(row, "name", "Name"))

    if not message:
        issues.append(
            make_issue(row, "message", "error", "missing_message", "Message/metadescription is missing.")
        )
        return issues

    if name and message == name:
        issues.append(
            make_issue(
                row,
                "message",
                "error",
                "message_matches_name",
                "Message exactly matches the name/title and should be rewritten.",
                message,
            )
        )
    elif repeat_mode == "substring" and name and message_repeats_title(name, message):
        issues.append(
            make_issue(
                row,
                "message",
                "warning",
                "message_repeats_title",
                "Message substantially repeats text from the meta title.",
                message,
            )
        )
    elif repeat_mode == "near_identical" and name and message_nearly_identical_to_title(name, message):
        issues.append(
            make_issue(
                row,
                "message",
                "warning",
                "message_nearly_identical_to_title",
                "Message is nearly identical to the meta title and should be rewritten.",
                message,
            )
        )

    if len(message) > 160:
        issues.append(
            make_issue(
                row,
                "message",
                "warning",
                "message_over_160_chars",
                f"Message is {len(message)} characters; target length is 155-160.",
                message,
            )
        )

    return issues


def _audit_product_tags(row: dict[str, str]) -> list[Issue]:
    issues: list[Issue] = []
    tags = collect_tag_values(row, PRODUCT_TAG_PREFIX)
    field = PRODUCT_TAG_PREFIX

    if not tags:
        issues.append(
            make_issue(
                row,
                field,
                "error",
                "missing_product_tags",
                "At least one product tag is required.",
            )
        )
        return issues

    if len(tags) > 2:
        issues.append(
            make_issue(
                row,
                field,
                "error",
                "too_many_product_tags",
                f"Found {len(tags)} product tags; usually no more than 2.",
                ", ".join(tags),
            )
        )

    if not get_primary_tag_value(row, PRIMARY_PRODUCT_FIELDS):
        issues.append(
            make_issue(
                row,
                PRIMARY_PRODUCT_FIELDS[0],
                "warning",
                "missing_primary_product_tag",
                "Select a primary product tag when product tags are present.",
                ", ".join(tags),
            )
        )

    return issues


def _audit_topic_tags(row: dict[str, str]) -> list[Issue]:
    issues: list[Issue] = []
    tags = collect_tag_values(row, TOPIC_TAG_PREFIX)
    field = TOPIC_TAG_PREFIX

    if not tags:
        issues.append(
            make_issue(
                row,
                field,
                "error",
                "missing_topic_tags",
                "At least one topic tag is required.",
            )
        )
        return issues

    if len(tags) > 2:
        issues.append(
            make_issue(
                row,
                field,
                "error",
                "too_many_topic_tags",
                f"Found {len(tags)} topic tags; usually no more than 1-2.",
                ", ".join(tags),
            )
        )

    if not get_primary_tag_value(row, PRIMARY_TOPIC_FIELDS):
        issues.append(
            make_issue(
                row,
                PRIMARY_TOPIC_FIELDS[0],
                "warning",
                "missing_primary_topic_tag",
                "Select a primary topic tag when topic tags are present.",
                ", ".join(tags),
            )
        )

    return issues
