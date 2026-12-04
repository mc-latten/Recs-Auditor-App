"""Tests for Product pages (All languages) audit profile."""

from audit.engine import audit_csv_text
from audit.row_utils import (
    message_nearly_identical_to_title,
    message_repeats_title,
    title_message_similarity,
)


CLEAN_PRODUCT_PAGE = (
    "id,name,message,language,category,taxonomy-product,taxonomy-product-primary,"
    "taxonomy-product-line\n"
    "300_rh_en,Red Hat OpenShift AI,Build and deploy AI models with Red Hat OpenShift AI "
    "on your hybrid cloud.,en,page,s781,s781,OpenShift\n"
)

TITLE_IN_DESCRIPTION = (
    "id,name,message,language,category,taxonomy-product,taxonomy-product-primary,"
    "taxonomy-product-line\n"
    "301_rh_en,Red Hat OpenShift AI,Learn how Red Hat OpenShift AI helps teams train and "
    "serve models across hybrid cloud.,en,page,s781,s781,OpenShift\n"
)

NEARLY_IDENTICAL = (
    "id,name,message,language,category,taxonomy-product,taxonomy-product-primary,"
    "taxonomy-product-line\n"
    "305_rh_en,Red Hat OpenShift AI,Red Hat OpenShift AI.,en,page,s781,s781,OpenShift\n"
)

EXACT_MATCH = (
    "id,name,message,language,category,taxonomy-product,taxonomy-product-primary,"
    "taxonomy-product-line\n"
    "302_rh_en,Red Hat OpenShift AI,Red Hat OpenShift AI,en,page,s781,s781,OpenShift\n"
)

MISSING_PRODUCT_TAGS = (
    "id,name,message,language,category,taxonomy-product-line\n"
    "303_rh_en,Red Hat OpenShift AI,Build and deploy AI models with Red Hat OpenShift AI "
    "on your hybrid cloud.,en,page,OpenShift\n"
)

MISSING_PRODUCT_LINE = (
    "id,name,message,language,category,taxonomy-product,taxonomy-product-primary\n"
    "306_rh_en,Red Hat OpenShift AI,Build and deploy AI models with Red Hat OpenShift AI "
    "on your hybrid cloud.,en,page,s781,s781\n"
)

BLANK_PRODUCT_LINE = (
    "id,name,message,language,category,taxonomy-product,taxonomy-product-primary,"
    "taxonomy-product-line\n"
    "307_rh_en,Red Hat OpenShift AI,Build and deploy AI models with Red Hat OpenShift AI "
    "on your hybrid cloud.,en,page,s781,s781,\n"
)

NO_TOPIC_COLUMNS = (
    "id,name,message,language,category,taxonomy-product,taxonomy-product-primary,"
    "taxonomy-product-line\n"
    "304_rh_fr,Titre produit OpenShift,"
    '"Planifiez, déployez et gérez les solutions Red Hat Advanced Cluster Management '
    'for Kubernetes.",fr,page,s781,s781,OpenShift\n'
)


def test_similarity_helpers_distinguish_mention_from_near_copy():
    title = "Red Hat OpenShift AI"
    mention = "Learn how Red Hat OpenShift AI helps teams train and serve models across hybrid cloud."
    near = "Red Hat OpenShift AI."

    assert message_repeats_title(title, mention)
    assert not message_nearly_identical_to_title(title, mention)
    assert title_message_similarity(title, mention) < 0.80

    assert message_nearly_identical_to_title(title, near)
    assert title_message_similarity(title, near) >= 0.80


def test_product_pages_passes_clean_row_without_topic_tags():
    result = audit_csv_text(CLEAN_PRODUCT_PAGE, profile_id="product_pages_all_langs")
    assert result["profile"] == "product_pages_all_langs"
    assert result["summary"]["rows_with_issues"] == 0


def test_product_pages_skips_topic_tag_rules():
    result = audit_csv_text(NO_TOPIC_COLUMNS, profile_id="product_pages_all_langs")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "missing_topic_tags" not in rules
    assert "too_many_topic_tags" not in rules
    assert "missing_primary_topic_tag" not in rules


def test_product_pages_allows_title_mention_in_real_description():
    result = audit_csv_text(TITLE_IN_DESCRIPTION, profile_id="product_pages_all_langs")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "message_repeats_title" not in rules
    assert "message_nearly_identical_to_title" not in rules


def test_product_pages_flags_nearly_identical_title_and_message():
    result = audit_csv_text(NEARLY_IDENTICAL, profile_id="product_pages_all_langs")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "message_nearly_identical_to_title" in rules


def test_product_pages_still_flags_exact_title_match():
    result = audit_csv_text(EXACT_MATCH, profile_id="product_pages_all_langs")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "message_matches_name" in rules


def test_product_pages_still_checks_product_tags():
    result = audit_csv_text(MISSING_PRODUCT_TAGS, profile_id="product_pages_all_langs")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "missing_product_tags" in rules


def test_product_pages_flags_missing_product_line():
    result = audit_csv_text(MISSING_PRODUCT_LINE, profile_id="product_pages_all_langs")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "missing_product_line" in rules


def test_product_pages_flags_blank_product_line():
    result = audit_csv_text(BLANK_PRODUCT_LINE, profile_id="product_pages_all_langs")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "missing_product_line" in rules


if __name__ == "__main__":
    test_similarity_helpers_distinguish_mention_from_near_copy()
    test_product_pages_passes_clean_row_without_topic_tags()
    test_product_pages_skips_topic_tag_rules()
    test_product_pages_allows_title_mention_in_real_description()
    test_product_pages_flags_nearly_identical_title_and_message()
    test_product_pages_still_flags_exact_title_match()
    test_product_pages_still_checks_product_tags()
    test_product_pages_flags_missing_product_line()
    test_product_pages_flags_blank_product_line()
    print("All tests passed.")
