"""Lightweight language detection helpers for Recs metadata auditing."""

from __future__ import annotations

import re
from dataclasses import dataclass

JAPANESE_RE = re.compile(r"[\u3040-\u309F\u30A0-\u30FF]")
CJK_RE = re.compile(r"[\u4E00-\u9FFF]")
KOREAN_RE = re.compile(r"[\uAC00-\uD7AF]")
LATIN_RE = re.compile(r"[A-Za-z]")

FRENCH_MARKERS = re.compile(
    r"\b(les|des|pour|avec|dans|vos|nos|cette|certification|compétences|renouvelez)\b",
    re.I,
)
GERMAN_MARKERS = re.compile(
    r"\b(und|für|ihre|zertifizierung|werden|kostenlose|beschreibt|fähigkeit)\b",
    re.I,
)
SPANISH_MARKERS = re.compile(
    r"\b(para|certificación|aprenda|demuestre|habilidades|mantenga|domine)\b",
    re.I,
)
ITALIAN_MARKERS = re.compile(
    r"\b(della|certificazione|competenze|aggiornate|massimizza|professionale)\b",
    re.I,
)
PORTUGUESE_MARKERS = re.compile(
    r"\b(para|certificação|habilidades|domine|mantenha|aprenda|profissional|disponíveis|exames|oferecem)\b",
    re.I,
)
ENGLISH_MARKERS = re.compile(
    r"\b(the|and|for|with|your|this|that|learn|certification|training|course|exam|demonstrate|skills)\b",
    re.I,
)

# Red Hat product names and certification titles are kept in English inside localized copy.
# Match only Title Case / acronym tokens after "Red Hat" so localized words are not consumed.
_RED_HAT_ENGLISH_WORD = (
    r"(?:"
    r"[A-Z][\w®®-]*|"
    r"in|for|and|with|the|of|to|on|"
    r"®|\u00ae"
    r")"
)
RED_HAT_ENGLISH_SEGMENT_RE = re.compile(rf"Red\s*Hat(?:\s+{_RED_HAT_ENGLISH_WORD})*")
DASH_ENGLISH_SEGMENT_RE = re.compile(r"-\s*[A-Z][\w\s-]*\s*-")
PAREN_ENGLISH_ABBREV_RE = re.compile(r"\([A-Z][A-Z0-9\s-]*\)")
ENGLISH_TITLE_PHRASE_RE = re.compile(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+\b")
ENGLISH_PRODUCT_TOKEN_RE = re.compile(
    r"\b(?:OpenShift(?:®|\u00ae)?|Kubernetes|Ansible|3scale|Ceph|Granite|RHEL|RHCE|RHCSA|RHCA|RHCDS)\b",
    re.I,
)

LANG_CHAR_PATTERNS: dict[str, re.Pattern[str]] = {
    "es": re.compile(r"[áéíóúüñ¿¡]", re.I),
    "fr": re.compile(r"[àâçéèêëîïôùûü]", re.I),
    "de": re.compile(r"[äöüß]", re.I),
    "it": re.compile(r"[àèéìòù]", re.I),
    "pt": re.compile(r"[áàâãéêíóôõúç]", re.I),
}

MESSAGE_MARKERS: dict[str, re.Pattern[str]] = {
    "es": re.compile(
        r"\b(para|certificación|certificado|aprenda|demuestre|habilidades|mantenga|domine|busque|verifique|"
        r"credenciales|profesional|sus|vigencia|especialistas|aprueben|examen|podrán|demostrar|pueden|"
        r"configurar|administrar|entornos|máquinas)\b",
        re.I,
    ),
    "fr": re.compile(
        r"\b(les|des|pour|avec|dans|vos|nos|cette|certification|compétences|renouvelez|professionnel|"
        r"vérifier|renouvelez|informatique|certifications|spécialiste|certifié|conteneurs|administrateur|"
        r"système|architecte|développement|applications|ingénieur|gestion|sécurité|titulaire|candidat|"
        r"examens|individuels|renouvellement|format|effectuer|permet|passer|conviennent|planifiez|"
        r"déployez|gérez|titulaire|prouvez|capacités|connaissances|aptitude|mesure|spécialistes)\b",
        re.I,
    ),
    "de": re.compile(
        r"\b(und|für|ihre|zertifizierung|werden|kostenlose|beschreibt|fähigkeit|erwerben|fähigkeiten|"
        r"automatisierung|systeme|verwalten|kenntnisse|fähigkeiten|exzellente|fertigkeiten|verwaltung|"
        r"unternehmens|ein|mit|der|von|hat|sind|eine|dem|des)\b",
        re.I,
    ),
    "it": re.compile(
        r"\b(della|certificazione|competenze|aggiornate|massimizza|professionale|dimostra|conoscenze|"
        r"capacità|corso|esame|grado|candidato|consegue|titolo|dimostrato|disporre|necessarie|"
        r"distribuisci|gestisci|applicazioni|eseguite|virtuali|macchine|cluster)\b",
        re.I,
    ),
    "pt": re.compile(
        r"\b(para|certificação|habilidades|domine|mantenha|aprenda|profissional|disponíveis|exames|"
        r"oferecem|gerenciar|concedido|demonstrou|capacidade|planeje|implante|máquinas|virtuais)\b",
        re.I,
    ),
    "en": ENGLISH_MARKERS,
}

KEEP_ENGLISH_TITLE_LANGS = {"es", "pt", "de", "ko", "it"}
TRANSLATED_TITLE_LANGS = {"zh", "fr", "ja"}


def normalize_lang(language: str | None) -> str:
    lang = (language or "en").lower().strip()
    if lang.startswith("pt"):
        return "pt"
    if lang.startswith("zh"):
        return "zh"
    return lang.split("-")[0]


def base_entity_id(row_id: str) -> str:
    if "_rh_" in row_id:
        return row_id.split("_rh_", 1)[0]
    return row_id


def strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text or "").replace("&nbsp;", " ")


def normalize_text(text: str) -> str:
    return " ".join(strip_html(text).split())


@dataclass(frozen=True)
class ScriptProfile:
    japanese: int
    cjk: int
    korean: int
    latin: int
    total: int


def script_profile(text: str) -> ScriptProfile:
    cleaned = normalize_text(text)
    return ScriptProfile(
        japanese=len(JAPANESE_RE.findall(cleaned)),
        cjk=len(CJK_RE.findall(cleaned)),
        korean=len(KOREAN_RE.findall(cleaned)),
        latin=len(LATIN_RE.findall(cleaned)),
        total=max(len(cleaned), 1),
    )


def has_japanese(text: str) -> bool:
    profile = script_profile(text)
    return profile.japanese > 0 or "認定" in text


def has_chinese(text: str) -> bool:
    profile = script_profile(text)
    return profile.cjk > 0 and profile.japanese == 0


def has_korean(text: str) -> bool:
    return script_profile(text).korean > 0


def detect_language(text: str) -> str:
    cleaned = normalize_text(text)
    if not cleaned:
        return "unknown"

    profile = script_profile(cleaned)
    if profile.korean > 0:
        return "ko"
    if profile.japanese > 0 or "認定" in cleaned:
        return "ja"
    if profile.cjk > 0:
        return "zh"

    scores = {
        "fr": len(FRENCH_MARKERS.findall(cleaned)),
        "de": len(GERMAN_MARKERS.findall(cleaned)),
        "es": len(SPANISH_MARKERS.findall(cleaned)),
        "it": len(ITALIAN_MARKERS.findall(cleaned)),
        "pt": len(PORTUGUESE_MARKERS.findall(cleaned)),
        "en": len(ENGLISH_MARKERS.findall(cleaned)),
    }
    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return "en" if profile.latin > 0 else "unknown"
    if best == "en" and max(v for k, v in scores.items() if k != "en") >= scores["en"]:
        tied = [lang for lang, score in scores.items() if score == max(scores.values()) and lang != "en"]
        if tied:
            return tied[0]
    return best


def is_primarily_english(text: str) -> bool:
    cleaned = normalize_text(text)
    if not cleaned:
        return False
    profile = script_profile(cleaned)
    if profile.korean or profile.japanese or (profile.cjk and profile.latin <= profile.cjk):
        return False
    detected = detect_language(cleaned)
    if detected in {"en", "unknown"}:
        return True
    scores = {
        "fr": len(FRENCH_MARKERS.findall(cleaned)),
        "de": len(GERMAN_MARKERS.findall(cleaned)),
        "es": len(SPANISH_MARKERS.findall(cleaned)),
        "it": len(ITALIAN_MARKERS.findall(cleaned)),
        "pt": len(PORTUGUESE_MARKERS.findall(cleaned)),
        "en": len(ENGLISH_MARKERS.findall(cleaned)),
    }
    return scores["en"] >= scores.get(detected, 0)


def looks_translated(text: str, expected_lang: str) -> bool:
    expected = normalize_lang(expected_lang)
    if expected == "en":
        return is_primarily_english(text)

    detected = detect_language(text)
    if expected == "pt":
        return detected in {"pt", "es"} or bool(PORTUGUESE_MARKERS.search(text))
    if expected == "zh":
        return has_chinese(text)
    if expected == "ja":
        return has_japanese(text) or detected == "ja"
    return detected == expected or (expected == "fr" and detected in {"fr", "es"})


def strip_red_hat_english_segments(text: str) -> str:
    """Remove Red Hat product names, certification titles, and related English segments."""
    cleaned = normalize_text(text)
    for pattern in (
        RED_HAT_ENGLISH_SEGMENT_RE,
        DASH_ENGLISH_SEGMENT_RE,
        PAREN_ENGLISH_ABBREV_RE,
        ENGLISH_TITLE_PHRASE_RE,
        ENGLISH_PRODUCT_TOKEN_RE,
    ):
        cleaned = pattern.sub(" ", cleaned)
    return " ".join(cleaned.split())


def has_language_characters(text: str, lang: str) -> bool:
    pattern = LANG_CHAR_PATTERNS.get(normalize_lang(lang))
    return bool(pattern and pattern.search(text))


def message_marker_scores(text: str) -> dict[str, int]:
    cleaned = normalize_text(text)
    return {lang: len(pattern.findall(cleaned)) for lang, pattern in MESSAGE_MARKERS.items()}


def script_majority_matches(text: str, expected_lang: str) -> bool:
    expected = normalize_lang(expected_lang)
    profile = script_profile(text)
    meaningful = profile.japanese + profile.cjk + profile.korean + profile.latin
    if meaningful == 0:
        return True

    if expected == "ja":
        ja_chars = profile.japanese + profile.cjk
        return ja_chars >= meaningful / 2
    if expected == "zh":
        return profile.cjk >= meaningful / 2 and profile.japanese == 0
    if expected == "ko":
        return profile.korean >= meaningful / 2
    return False


def looks_translated_lenient(text: str, expected_lang: str) -> bool:
    """Lenient check: English Red Hat product names are allowed; majority language wins."""
    expected = normalize_lang(expected_lang)
    stripped = strip_red_hat_english_segments(text)
    if not stripped:
        return expected == "en"

    if expected in {"ja", "zh", "ko"}:
        return script_majority_matches(stripped, expected)

    if expected == "en":
        return is_primarily_english(stripped)

    scores = message_marker_scores(stripped)
    expected_score = scores.get(expected, 0)
    english_score = scores.get("en", 0)

    if has_language_characters(stripped, expected):
        expected_score += 2

    if expected_score >= english_score and expected_score > 0:
        return True

    profile = script_profile(stripped)
    if profile.japanese or profile.korean or (profile.cjk and profile.cjk > profile.latin):
        return False

    if expected_score == 0 and english_score == 0:
        full_scores = message_marker_scores(text)
        expected_score = full_scores.get(expected, 0)
        english_score = full_scores.get("en", 0)
        if expected_score >= english_score and expected_score > 0:
            return True
        if has_language_characters(text, expected) or has_language_characters(stripped, expected):
            return True
        return not is_primarily_english(stripped or text)

    detected = detect_language(stripped)
    if detected == expected or (expected == "pt" and detected in {"pt", "es"}):
        return True
    if expected == "fr" and detected in {"fr", "es"}:
        return True

    return expected_score > english_score


def looks_translated_message(text: str, expected_lang: str) -> bool:
    """Lenient message check: English Red Hat product names are allowed; majority language wins."""
    return looks_translated_lenient(text, expected_lang)


def looks_translated_title(text: str, expected_lang: str) -> bool:
    """Lenient title check: English Red Hat product names are allowed; majority language wins."""
    return looks_translated_lenient(text, expected_lang)

def is_course_plus_exam_name(name: str) -> bool:
    lowered = name.lower()
    return " and exam" in lowered or " with exam" in lowered or "＋" in name or "+" in name


def is_technologist_in_pattern(name: str) -> bool:
    return bool(re.search(r"\bin\b", name, re.I)) and "technologist" in name.lower()


def needs_ja_dash_title_pattern(english_name: str) -> bool:
    lowered = english_name.lower()
    if is_technologist_in_pattern(english_name):
        return True
    return "certified specialist" in lowered or "certified technologist" in lowered


def matches_ja_dash_title_pattern(name: str) -> bool:
    if "認定" not in name:
        return False
    if re.search(r"認定(技術者|スペシャリスト)\s*-", name):
        return True
    return name.count("-") >= 2 and " - " in name


ALLOWED_CONTENT_CATEGORIES = {"certification"}
INVALID_CONTENT_TYPE_LABELS = {
    "blog": "blog",
    "training": "training",
    "event_webinar": "webinar",
}
