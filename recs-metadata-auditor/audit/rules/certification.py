"""Certification metadata rules for all languages."""

from __future__ import annotations

from audit.models import Issue, make_issue
from audit.language import (
    ALLOWED_CONTENT_CATEGORIES,
    INVALID_CONTENT_TYPE_LABELS,
    TRANSLATED_TITLE_LANGS,
    base_entity_id,
    detect_language,
    has_japanese,
    is_course_plus_exam_name,
    is_primarily_english,
    looks_translated_message,
    looks_translated_title,
    matches_ja_dash_title_pattern,
    needs_ja_dash_title_pattern,
    normalize_lang,
    normalize_text,
    strip_red_hat_english_segments,
)
from audit.row_utils import get_content_type, get_display_category, get_field


def build_reference_index(rows: list[dict[str, str]]) -> dict[str, dict[str, dict[str, str]]]:
    index: dict[str, dict[str, dict[str, str]]] = {}
    for row in rows:
        entity_id = get_field(row, "id", "ID")
        if not entity_id:
            continue
        base = base_entity_id(entity_id)
        lang = normalize_lang(get_field(row, "language", "Language"))
        index.setdefault(base, {})[lang] = row
    return index


def audit_invalid_content_type(row: dict[str, str]) -> list[Issue]:
    category = get_content_type(row)
    source_field = (
        "recommendationsGroup"
        if get_field(row, "recommendationsGroup", "recommendationsgroup", "recommendations_group")
        else "category"
    )
    if not category:
        return [
            make_issue(
                row,
                source_field,
                "error",
                "invalid_content_type",
                "Row is missing a category/recommendationsGroup value. This audit expects Certification content only.",
            )
        ]
    if category in ALLOWED_CONTENT_CATEGORIES:
        return []

    label = INVALID_CONTENT_TYPE_LABELS.get(category, category.replace("_", " "))
    return [
        make_issue(
            row,
            source_field,
            "error",
            "invalid_content_type",
            f"Unexpected content type '{label}'. This audit expects Certification rows only.",
            get_display_category(row),
        )
    ]


def _get_title_for_audit(row: dict[str, str], english_row: dict[str, str]) -> tuple[str, str]:
    lang = normalize_lang(get_field(row, "language", "Language"))
    page_title = normalize_text(get_field(row, "pageTitle", "pagetitle"))
    name = normalize_text(get_field(row, "name", "Name"))
    english_page_title = normalize_text(get_field(english_row, "pageTitle", "pagetitle"))
    english_name = normalize_text(get_field(english_row, "name", "Name"))

    if lang in {"fr", "ja"} and page_title:
        return page_title, english_page_title or english_name
    return name, english_name


def audit_certification_name(row: dict[str, str], english_row: dict[str, str]) -> list[Issue]:
    issues: list[Issue] = []
    name = normalize_text(get_field(row, "name", "Name"))
    title, english_title = _get_title_for_audit(row, english_row)
    lang = normalize_lang(get_field(row, "language", "Language"))
    if not name and not title:
        return issues

    if lang in TRANSLATED_TITLE_LANGS:
        if english_title and title == english_title:
            issues.append(
                make_issue(
                    row,
                    "name",
                    "error",
                    "cert_title_not_translated",
                    f"Certification title for {lang.upper()} appears untranslated (matches English).",
                    title or name,
                )
            )

    if lang == "ja":
        english_name = normalize_text(get_field(english_row, "name", "Name"))
        if is_course_plus_exam_name(title or name):
            if not (is_primarily_english(title or name) and has_japanese(title or name)):
                issues.append(
                    make_issue(
                        row,
                        "name",
                        "error",
                        "ja_course_plus_exam_title",
                        "Japanese course + exam titles should combine English course wording with a Japanese certification/exam name.",
                        title or name,
                    )
                )
        elif needs_ja_dash_title_pattern(english_name or title or name):
            if not matches_ja_dash_title_pattern(title or name):
                issues.append(
                    make_issue(
                        row,
                        "name",
                        "error",
                        "ja_dash_title_pattern",
                        "Japanese certification titles should use the Red Hat 認定… - Product/Work (EN) - dash pattern.",
                        title or name,
                    )
                )
        elif not has_japanese(title or name):
            issues.append(
                make_issue(
                    row,
                    "name",
                    "error",
                    "ja_cert_title_not_japanese",
                    "Japanese certification/exam titles should be translated into Japanese.",
                    title or name,
                )
            )

    if lang == "zh" and not looks_translated_title(title or name, "zh"):
        issues.append(
            make_issue(
                row,
                "name",
                "error",
                "cert_title_not_chinese",
                "Chinese certification titles should be translated into Chinese.",
                title or name,
            )
        )

    if lang == "fr" and not looks_translated_title(title or name, "fr"):
        issues.append(
            make_issue(
                row,
                "name",
                "error",
                "cert_title_not_french",
                "French certification titles should be translated into French.",
                title or name,
            )
        )

    return issues


def audit_message(row: dict[str, str], english_message: str) -> list[Issue]:
    issues: list[Issue] = []
    message = normalize_text(get_field(row, "message", "Message"))
    name = normalize_text(get_field(row, "name", "Name"))
    lang = normalize_lang(get_field(row, "language", "Language"))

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


def audit_row_cert_all_langs(
    row: dict[str, str],
    reference_index: dict[str, dict[str, dict[str, str]]],
) -> list[Issue]:
    issues: list[Issue] = []
    entity_id = get_field(row, "id", "ID")
    base = base_entity_id(entity_id) if entity_id else ""
    english_row = reference_index.get(base, {}).get("en", {})
    english_message = normalize_text(get_field(english_row, "message", "Message"))

    name = normalize_text(get_field(row, "name", "Name"))
    category = get_content_type(row)

    issues.extend(audit_invalid_content_type(row))
    if category not in ALLOWED_CONTENT_CATEGORIES:
        return issues

    if not name:
        issues.append(
            make_issue(row, "name", "error", "missing_name", "Name/metatitle is missing.")
        )

    issues.extend(audit_message(row, english_message))

    if name or get_field(row, "pageTitle", "pagetitle"):
        issues.extend(audit_certification_name(row, english_row))

    return issues
