"""Audit profile definitions."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AuditProfile:
    id: str
    label: str
    download_slug: str


GENERAL_EN = AuditProfile(
    id="general_en",
    label="General EN (Primary requirements)",
    download_slug="general-en",
)

GENERAL_ALL_LANGS = AuditProfile(
    id="general_all_langs",
    label="General (All languages)",
    download_slug="general-all-langs",
)

PRODUCT_PAGES_ALL_LANGS = AuditProfile(
    id="product_pages_all_langs",
    label="Product pages (All languages)",
    download_slug="product-pages-all-langs",
)

CERT_ALL_LANGS = AuditProfile(
    id="cert_all_langs",
    label="Certifications (All languages)",
    download_slug="cert-all-langs",
)

PROFILES: dict[str, AuditProfile] = {
    GENERAL_EN.id: GENERAL_EN,
    GENERAL_ALL_LANGS.id: GENERAL_ALL_LANGS,
    PRODUCT_PAGES_ALL_LANGS.id: PRODUCT_PAGES_ALL_LANGS,
    CERT_ALL_LANGS.id: CERT_ALL_LANGS,
}

DEFAULT_PROFILE_ID = GENERAL_EN.id


def get_profile(profile_id: str | None) -> AuditProfile:
    if profile_id and profile_id in PROFILES:
        return PROFILES[profile_id]
    return PROFILES[DEFAULT_PROFILE_ID]
