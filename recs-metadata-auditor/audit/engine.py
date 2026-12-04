"""Audit engine for Adobe Recommendations metadata CSV files."""

from __future__ import annotations

import csv
import io
from dataclasses import asdict, dataclass
from typing import Any

from audit.csv_export import annotate_rows_for_csv, order_csv_fieldnames
from audit.models import Issue, make_issue
from audit.profiles import get_profile
from audit.row_utils import get_field
from audit.rule_styles import rule_styles_for_api
from audit.rules.certification import audit_row_cert_all_langs, build_reference_index
from audit.rules.general_all_langs import audit_row_general_all_langs
from audit.rules.primary_en import audit_row_general_en
from audit.rules.product_pages import audit_row_product_pages_all_langs

__all__ = ["Issue", "make_issue", "audit_csv_text"]


@dataclass
class AuditSummary:
    total_rows: int
    rows_with_issues: int
    issue_counts: dict[str, int]
    severity_counts: dict[str, int]


def audit_row(
    row: dict[str, str],
    reference_index: dict[str, dict[str, dict[str, str]]],
    profile_id: str,
) -> list[Issue]:
    if profile_id == "cert_all_langs":
        return audit_row_cert_all_langs(row, reference_index)
    if profile_id == "general_all_langs":
        return audit_row_general_all_langs(row, reference_index)
    if profile_id == "product_pages_all_langs":
        return audit_row_product_pages_all_langs(row, reference_index)
    return audit_row_general_en(row)


def audit_rows(
    rows: list[dict[str, str]],
    profile_id: str = "general_en",
) -> tuple[list[Issue], AuditSummary]:
    reference_index = build_reference_index(rows)
    all_issues: list[Issue] = []
    rows_with_issues: set[str] = set()

    for row in rows:
        row_issues = audit_row(row, reference_index, profile_id)
        if row_issues:
            row_key = get_field(row, "id", "ID") or str(len(rows_with_issues))
            rows_with_issues.add(row_key)
        all_issues.extend(row_issues)

    issue_counts: dict[str, int] = {}
    severity_counts: dict[str, int] = {}
    for issue in all_issues:
        issue_counts[issue.rule] = issue_counts.get(issue.rule, 0) + 1
        severity_counts[issue.severity] = severity_counts.get(issue.severity, 0) + 1

    summary = AuditSummary(
        total_rows=len(rows),
        rows_with_issues=len(rows_with_issues),
        issue_counts=issue_counts,
        severity_counts=severity_counts,
    )
    return all_issues, summary


def parse_csv_text(csv_text: str) -> list[dict[str, str]]:
    reader = csv.DictReader(io.StringIO(csv_text))
    return [dict(row) for row in reader]


def annotate_rows(
    rows: list[dict[str, str]],
    issues: list[Issue],
    profile_id: str,
) -> list[dict[str, str]]:
    return annotate_rows_for_csv(rows, issues, profile_id)


def rows_to_csv(rows: list[dict[str, str]]) -> str:
    if not rows:
        return ""
    fieldnames = order_csv_fieldnames(rows)
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def audit_csv_text(csv_text: str, profile_id: str | None = None) -> dict[str, Any]:
    profile = get_profile(profile_id)
    rows = parse_csv_text(csv_text)
    issues, summary = audit_rows(rows, profile.id)
    annotated = annotate_rows(rows, issues, profile.id)
    return {
        "profile": profile.id,
        "profile_label": profile.label,
        "issues": [asdict(issue) for issue in issues],
        "summary": asdict(summary),
        "annotated_csv": rows_to_csv(annotated),
        "annotated_rows": annotated,
        "rule_styles": rule_styles_for_api(summary.issue_counts),
        "columns": list(rows[0].keys()) if rows else [],
    }
