"""Primary metadata requirements for all languages and content types."""

from __future__ import annotations

from audit.language import (
    base_entity_id,
    detect_language,
    is_primarily_english,
    looks_translated_message,
    normalize_lang,
    normalize_text,
    strip_red_hat_english_segments,
)
from audit.models import Issue, make_issue
from audit.row_utils import get_field
from audit.rules.primary_en import (
    _audit_message,
    _audit_name,
    _audit_product_tags,
    _audit_topic_tags,
)


def _audit_message_language(row: dict[str, str], english_message: str) -> list[Issue]:
    issues: list[Issue] = []
    message = normalize_text(get_field(row, "message", "Message"))
    lang = normalize_lang(get_field(row, "language", "Language"))

    if not message:
        return issues

    if lang != "en":
        if english_message and message == english_message:
            issues.append(
                make_issue(
                    row,
                    "message",
                    "error",
                    "message_not_translated",
                    f"Message appears untranslated (matches English source) for language {lang.upper()}.",
                    message,
                )
            )
        elif not looks_translated_message(message, lang):
            detected = detect_language(strip_red_hat_english_segments(message) or message)
            issues.append(
                make_issue(
                    row,
                    "message",
                    "error",
                    "message_wrong_language",
                    f"Message does not appear to be in {lang.upper()} (detected {detected.upper()}).",
                    message,
                )
            )
    elif not is_primarily_english(message):
        detected = detect_language(message)
        issues.append(
            make_issue(
                row,
                "message",
                "error",
                "message_wrong_language",
                f"English row message does not appear to be in English (detected {detected.upper()}).",
                message,
            )
        )

    return issues


def audit_row_general_all_langs(
    row: dict[str, str],
    reference_index: dict[str, dict[str, dict[str, str]]],
) -> list[Issue]:
    entity_id = get_field(row, "id", "ID")
    base = base_entity_id(entity_id) if entity_id else ""
    english_row = reference_index.get(base, {}).get("en", {})
    english_message = normalize_text(get_field(english_row, "message", "Message"))

    issues: list[Issue] = []
    issues.extend(_audit_name(row))
    issues.extend(_audit_message(row))
    issues.extend(_audit_message_language(row, english_message))
    issues.extend(_audit_product_tags(row))
    issues.extend(_audit_topic_tags(row))
    return issues
