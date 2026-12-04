"""Tests for General EN audit profile."""

from audit.engine import audit_csv_text


SAMPLE_ROW = (
    "id,name,message,language,category,taxonomy-product,taxonomy-product-primary,taxonomy-topic,taxonomy-topic-primary\n"
    "100_rh_en,Short English title,This is a valid English message for testing the auditor.,en,blog,s781,s781,s718,s718\n"
)

NON_EN_ROW = (
    "id,name,message,language,category,taxonomy-product,taxonomy-topic\n"
    "101_rh_fr,Titre,Tres bien,fr,blog,s781,s718\n"
)

MISSING_TAGS = (
    "id,name,message,language,category\n"
    "102_rh_en,Short English title,This is a valid English message for testing the auditor.,en,blog\n"
)


def test_general_en_passes_clean_row():
    result = audit_csv_text(SAMPLE_ROW, profile_id="general_en")
    assert result["summary"]["rows_with_issues"] == 0


def test_general_en_flags_non_english():
    result = audit_csv_text(NON_EN_ROW, profile_id="general_en")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "wrong_language_for_profile" in rules


def test_general_en_flags_missing_tags():
    result = audit_csv_text(MISSING_TAGS, profile_id="general_en")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "missing_product_tags" in rules
    assert "missing_topic_tags" in rules


def test_export_includes_audit_profile():
    result = audit_csv_text(MISSING_TAGS, profile_id="general_en")
    assert "audit_profile" in result["annotated_csv"]
    assert "general_en" in result["annotated_csv"]


def test_export_uses_field_grouped_audit_columns():
    result = audit_csv_text(MISSING_TAGS, profile_id="general_en")
    header_line = result["annotated_csv"].splitlines()[0]
    headers = header_line.split(",")

    assert headers[-1] == "audit_issues"
    assert "audit_title_issues" in headers
    assert "audit_description_issues" in headers
    assert "audit_product_taxonomy_issues" in headers
    assert "audit_topic_taxonomy_issues" in headers
    assert "audit_rule_ids" not in headers
    assert "audit_rules" not in headers
    assert "flagged_fields" not in headers
    assert "audit_notes" not in headers
    assert not any(header.startswith("audit_rules__") for header in headers)
    assert "⚠" not in result["annotated_csv"]
    assert "[error] Missing product tags |" in result["annotated_csv"]
    assert "[error] Missing topic tags |" in result["annotated_csv"]
    assert "[error] missing_product_tags | Missing product tags | taxonomy-product |" in result[
        "annotated_csv"
    ]


def test_general_en_flags_trademark_in_title():
    csv_text = (
        "id,name,message,language,category,taxonomy-product,taxonomy-product-primary,"
        "taxonomy-topic,taxonomy-topic-primary\n"
        "103_rh_en,Red Hat® OpenShift,Valid message text here for audit.,en,blog,"
        "s781,s781,s718,s718\n"
    )
    result = audit_csv_text(csv_text, profile_id="general_en")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "name_contains_trademark" in rules


def test_general_en_flags_too_many_product_tags():
    csv_text = (
        "id,name,message,language,category,taxonomy-product,taxonomy-product.0,"
        "taxonomy-product.1,taxonomy-product-primary,taxonomy-topic,taxonomy-topic-primary\n"
        "104_rh_en,Short title,Valid message text here for audit.,en,blog,"
        "s781,s782,s783,s781,s718,s718\n"
    )
    result = audit_csv_text(csv_text, profile_id="general_en")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "too_many_product_tags" in rules


def test_xlsx_export_builds_bytes():
    from audit.models import Issue
    from audit.xlsx_export import rows_to_xlsx_bytes

    rows = [{"id": "1", "name": "⚠ Bad", "audit_profile": "general_en"}]
    issues = [
        Issue(
            row_id="1",
            field="name",
            severity="error",
            rule="missing_name",
            message="test",
            language="en",
            category="blog",
            value="Bad",
        )
    ]
    data = rows_to_xlsx_bytes(rows, issues)
    assert data[:2] == b"PK"


def test_cert_profile_still_flags_invalid_content_type():
    csv_text = "id,name,message,language,category\n999_rh_en,Title,Message text,en,blog\n"
    result = audit_csv_text(csv_text, profile_id="cert_all_langs")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "invalid_content_type" in rules


if __name__ == "__main__":
    test_general_en_passes_clean_row()
    test_general_en_flags_non_english()
    test_general_en_flags_missing_tags()
    test_export_includes_audit_profile()
    test_export_uses_field_grouped_audit_columns()
    test_general_en_flags_trademark_in_title()
    test_general_en_flags_too_many_product_tags()
    test_xlsx_export_builds_bytes()
    test_cert_profile_still_flags_invalid_content_type()
    print("test_primary_en.py passed")
