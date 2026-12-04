"""Tests for General (All languages) audit profile."""

from audit.engine import audit_csv_text


CLEAN_MULTI_LANG = (
    "id,name,message,language,category,taxonomy-product,taxonomy-product-primary,"
    "taxonomy-topic,taxonomy-topic-primary\n"
    "200_rh_en,Short English title,This is a valid English message for testing the auditor.,"
    "en,page,s781,s781,s718,s718\n"
    '200_rh_fr,Titre produit court,"Planifiez, déployez et gérez les solutions Red Hat Advanced '
    'Cluster Management for Kubernetes.",fr,page,s781,s781,s718,s718\n'
)

UNTRANSLATED_MESSAGE = (
    "id,name,message,language,category,taxonomy-product,taxonomy-product-primary,"
    "taxonomy-topic,taxonomy-topic-primary\n"
    "201_rh_en,Short English title,This is a valid English message for testing the auditor.,"
    "en,page,s781,s781,s718,s718\n"
    "201_rh_de,Kurzer Produkttitel,This is a valid English message for testing the auditor.,"
    "de,page,s781,s781,s718,s718\n"
)

WRONG_LANGUAGE_MESSAGE = (
    "id,name,message,language,category,taxonomy-product,taxonomy-product-primary,"
    "taxonomy-topic,taxonomy-topic-primary\n"
    "202_rh_it,Titolo prodotto,Deploy and manage virtual machines running in a Red Hat "
    "OpenShift Virtualization environment.,it,page,s781,s781,s718,s718\n"
)

MISSING_TAGS_FR = (
    "id,name,message,language,category\n"
    '203_rh_fr,Titre produit court,"Planifiez, déployez et gérez les solutions Red Hat Advanced '
    'Cluster Management for Kubernetes.",fr,page\n'
)


def test_general_all_langs_accepts_localized_rows():
    result = audit_csv_text(CLEAN_MULTI_LANG, profile_id="general_all_langs")
    assert result["summary"]["rows_with_issues"] == 0
    assert result["profile"] == "general_all_langs"


def test_general_all_langs_does_not_require_english_only():
    result = audit_csv_text(CLEAN_MULTI_LANG, profile_id="general_all_langs")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "wrong_language_for_profile" not in rules


def test_general_all_langs_flags_untranslated_message():
    result = audit_csv_text(UNTRANSLATED_MESSAGE, profile_id="general_all_langs")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "message_not_translated" in rules


def test_general_all_langs_flags_wrong_language_message():
    result = audit_csv_text(WRONG_LANGUAGE_MESSAGE, profile_id="general_all_langs")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "message_wrong_language" in rules


def test_general_all_langs_still_checks_primary_tags():
    result = audit_csv_text(MISSING_TAGS_FR, profile_id="general_all_langs")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "missing_product_tags" in rules
    assert "missing_topic_tags" in rules


def test_general_all_langs_skips_cert_title_rules():
    csv_text = (
        "id,name,message,language,category,taxonomy-product,taxonomy-product-primary,"
        "taxonomy-topic,taxonomy-topic-primary\n"
        "204_rh_ja,Red Hat Certified Specialist in Containers,"
        "IT スキルと Red Hat 認定資格を最新の状態に維持します。,"
        "ja,page,s781,s781,s718,s718\n"
    )
    result = audit_csv_text(csv_text, profile_id="general_all_langs")
    rules = {issue["rule"] for issue in result["issues"]}
    assert "ja_dash_title_pattern" not in rules
    assert "ja_cert_title_not_japanese" not in rules
    assert "cert_title_not_translated" not in rules


if __name__ == "__main__":
    test_general_all_langs_accepts_localized_rows()
    test_general_all_langs_does_not_require_english_only()
    test_general_all_langs_flags_untranslated_message()
    test_general_all_langs_flags_wrong_language_message()
    test_general_all_langs_still_checks_primary_tags()
    test_general_all_langs_skips_cert_title_rules()
    print("All tests passed.")
