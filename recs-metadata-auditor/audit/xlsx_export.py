"""Build Excel workbook with highlighted flagged cells."""

from __future__ import annotations

import io
from collections import defaultdict

from openpyxl import Workbook
from openpyxl.styles import PatternFill

from audit.csv_export import order_csv_fieldnames, resolve_row_key
from audit.rule_styles import get_rule_style

SEVERITY_RANK = {"warning": 1, "error": 2}


def _pick_fill_hex(issues: list) -> str:
    chosen = issues[0]
    best_rank = SEVERITY_RANK.get(chosen.severity, 0)
    for issue in issues:
        rank = SEVERITY_RANK.get(issue.severity, 0)
        if rank >= best_rank:
            best_rank = rank
            chosen = issue
    return get_rule_style(chosen.rule)["excel"]


def rows_to_xlsx_bytes(rows: list[dict[str, str]], issues: list) -> bytes:
    issues_by_row: dict[str, list] = defaultdict(list)
    issues_by_row_field: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    for issue in issues:
        issues_by_row[issue.row_id].append(issue)
        issues_by_row_field[issue.row_id][issue.field.lower()].append(issue)

    fieldnames = order_csv_fieldnames(rows)
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Audit"

    for col_index, name in enumerate(fieldnames, start=1):
        sheet.cell(row=1, column=col_index, value=name)

    for row_index, row in enumerate(rows, start=2):
        row_id = row.get("id") or row.get("ID") or ""
        row_field_issues = issues_by_row_field.get(row_id, {})
        for col_index, name in enumerate(fieldnames, start=1):
            sheet.cell(row=row_index, column=col_index, value=row.get(name, ""))

        for field, field_issues in row_field_issues.items():
            column = resolve_row_key(row, field)
            if not column or column not in fieldnames:
                continue
            col_index = fieldnames.index(column) + 1
            cell = sheet.cell(row=row_index, column=col_index)
            fill_hex = _pick_fill_hex(field_issues)
            cell.fill = PatternFill(fill_type="solid", fgColor=fill_hex)

    buffer = io.BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()
