"""Regression tests for lenient message language detection."""

from audit.language import looks_translated_message, strip_red_hat_english_segments


def test_strip_red_hat_preserves_localized_text():
    msg = (
        "Los especialistas que aprueben el examen Red Hat Certified Specialist "
        "in Cloud Infrastructure Exam podrán demostrar sus habilidades."
    )
    stripped = strip_red_hat_english_segments(msg)
    assert "podrán demostrar" in stripped
    assert "Red Hat" not in stripped


def test_localized_message_with_product_names_passes():
    cases = [
        ("es", "Busque a un profesional certificado de Red Hat hoy mismo o verifique sus credenciales."),
        ("it", "Un Red Hat Certified Specialist in API Management ha dimostrato di disporre delle competenze."),
        ("ja", "IT スキルと Red Hat 認定資格を最新の状態に維持します。"),
        ("ko", "Red Hat Certified Engineer(RHCE)는 Red Hat Enterprise Linux 시스템을 담당하는 관리자에게 필요한 지식."),
        ("it", "Distribuisci e gestisci applicazioni eseguite in un cluster Red Hat OpenShift Container Platform."),
        ("fr", "Planifiez, déployez et gérez les solutions Red Hat Advanced Cluster Management for Kubernetes."),
        ("de", "Ein Red Hat Certified Specialist in API Management hat exzellente Fertigkeiten in der Verwaltung von Unternehmens-APIs."),
        ("zh", "红帽认证容器和 Kubernetes 专家可帮助您有效掌握容器、Kubernetes 和红帽® OpenShift® 的基本知识。"),
    ]
    for lang, message in cases:
        assert looks_translated_message(message, lang), f"Expected pass for {lang}: {message[:60]}"


def test_untranslated_message_fails():
    cases = [
        ("de", "Deploy and manage virtual machines running in a Red Hat OpenShift Virtualization environment."),
        ("it", "This retired certification tested knowledge, skill, and ability to monitor and manage applications."),
        ("ko", "Red Hat Certified Specialist in OpenShift Virtualization Exam"),
    ]
    for lang, message in cases:
        assert not looks_translated_message(message, lang), f"Expected fail for {lang}: {message[:60]}"


def test_localized_french_titles_pass():
    from audit.language import looks_translated_title

    titles = [
        "Spécialiste certifié Red Hat en conteneurs et Kubernetes",
        "RHCSA (Administrateur système certifié Red Hat)",
        "Certification RHCA (Architecte certifié Red Hat)",
        "Examens individuels",
    ]
    for title in titles:
        assert looks_translated_title(title, "fr"), f"Expected pass for French title: {title}"


if __name__ == "__main__":
    test_strip_red_hat_preserves_localized_text()
    test_localized_message_with_product_names_passes()
    test_localized_french_titles_pass()
    test_untranslated_message_fails()
    print("All tests passed.")
