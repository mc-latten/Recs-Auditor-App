"""Build Google Sheets-friendly annotated CSV rows."""

from __future__ import annotations

from collections import defaultdict

from audit.rule_styles import FIELD_COLUMN_ALIASES, get_rule_style

AUDIT_META_COLUMNS = (
    "audit_profile",
    "audit_status",
    "audit_severities",
)

AUDIT_FIELD_COLUMNS = (
    "audit_title_issues",
    "audit_description_issues",
    "audit_product_taxonomy_issues",
    "audit_topic_taxonomy_issues",
)

AUDIT_SUMMARY_COLUMN = "audit_issues"

ALL_AUDIT_COLUMNS = (*AUDIT_META_COLUMNS, *AUDIT_FIELD_COLUMNS, AUDIT_SUMMARY_COLUMN)

FIELD_COLUMN_KEYS = {
    "title": "audit_title_issues",
    "description": "audit_description_issues",
    "product_taxonomy": "audit_product_taxonomy_issues",
    "topic_taxonomy": "audit_topic_taxonomy_issues",
}


def resolve_row_key(row: dict[str, str], field: str) -> str | None:
    lowered = {key.lower(): key for key in row.keys()}
    aliases = FIELD_COLUMN_ALIASES.get(field.lower(), (field,))
    for alias in aliases:
        if alias.lower() in lowered:
            value = lowered[alias.lower()]
            if row.get(value, "").strip():
                return value
    for alias in aliases:
        if alias.lower() in lowered:
            return lowered[alias.lower()]
    if field.lower() in lowered:
        return lowered[field.lower()]
    return None


def _classify_issue_field(field: str) -> str | None:
    normalized = field.lower().replace("_", "-")
    if normalized in {"name", "pagetitle"}:
        return "title"
    if normalized == "message":
        return "description"
    if normalized.startswith("taxonomy-product"):
        return "product_taxonomy"
    if normalized.startswith("taxonomy-topic"):
        return "topic_taxonomy"
    return None


def _format_field_issue(issue) -> str:
    rule_label = get_rule_style(issue.rule)["label"]
    return f"[{issue.severity}] {rule_label} | {issue.message}"


def _format_summary_issue(issue) -> str:
    rule_label = get_rule_style(issue.rule)["label"]
    return f"[{issue.severity}] {issue.rule} | {rule_label} | {issue.field} | {issue.message}"


def _join_issues(issues: list) -> str:
    return " || ".join(_format_field_issue(issue) for issue in issues)


def annotate_rows_for_csv(
    rows: list[dict[str, str]],
    issues: list,
    profile_id: str,
) -> list[dict[str, str]]:
    issues_by_row: dict[str, list] = defaultdict(list)
    for issue in issues:
        issues_by_row[issue.row_id].append(issue)

    annotated: list[dict[str, str]] = []

    for row in rows:
        row_id = row.get("id") or row.get("ID") or ""
        row_issues = issues_by_row.get(row_id, [])
        output = dict(row)
        output["audit_profile"] = profile_id

        severities_set: set[str] = set()
        issues_by_area: dict[str, list] = defaultdict(list)

        for issue in row_issues:
            severities_set.add(issue.severity)
            area = _classify_issue_field(issue.field)
            if area:
                issues_by_area[area].append(issue)

        for area, column in FIELD_COLUMN_KEYS.items():
            output[column] = _join_issues(issues_by_area.get(area, []))

        if row_issues:
            output["audit_status"] = "issues_found"
            output["audit_severities"] = ",".join(sorted(severities_set))
            output["audit_issues"] = " || ".join(
                _format_summary_issue(issue) for issue in row_issues
            )
        else:
            output["audit_status"] = "pass"
            output["audit_severities"] = ""
            output["audit_issues"] = ""

        annotated.append(output)

    return annotated


def order_csv_fieldnames(rows: list[dict[str, str]]) -> list[str]:
    if not rows:
        return []

    first = rows[0]
    original_columns = [key for key in first if key not in ALL_AUDIT_COLUMNS]

    fieldnames = list(original_columns)
    for key in ALL_AUDIT_COLUMNS:
        if key not in fieldnames:
            fieldnames.append(key)

    for row in rows[1:]:
        for key in row:
            if key not in fieldnames:
                fieldnames.append(key)

    return fieldnames
