"""Shared audit data models."""

from __future__ import annotations

from dataclasses import dataclass

from audit.row_utils import get_display_category, get_field


@dataclass
class Issue:
    row_id: str
    field: str
    severity: str
    rule: str
    message: str
    language: str
    category: str
    value: str = ""


def make_issue(
    row: dict[str, str],
    field: str,
    severity: str,
    rule: str,
    message: str,
    value: str = "",
) -> Issue:
    return Issue(
        row_id=get_field(row, "id", "ID"),
        field=field,
        severity=severity,
        rule=rule,
        message=message,
        language=get_field(row, "language", "Language"),
        category=get_display_category(row),
        value=value,
    )
