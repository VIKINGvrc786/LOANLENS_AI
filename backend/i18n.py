"""Internationalization (i18n) utilities for LoanLens AI.

Loads JSON locale bundles from the project-level ``locales/`` directory,
provides English fallback for missing languages or keys, and offers helpers
for regional-digit normalization and localized date formatting without ever
altering underlying financial calculations or extracted contractual values.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal, InvalidOperation
from functools import lru_cache
import json
from pathlib import Path
import re
from typing import Any

DEFAULT_LANGUAGE = "en"

LOCALES_DIR = Path(__file__).resolve().parent.parent / "locales"

SUPPORTED_LANGUAGES: list[dict[str, str]] = [
    {"code": "en", "name": "English", "native_name": "English", "script": "Latin"},
    {"code": "hi", "name": "Hindi", "native_name": "हिन्दी", "script": "Devanagari"},
    {"code": "mr", "name": "Marathi", "native_name": "मराठी", "script": "Devanagari"},
    {"code": "gu", "name": "Gujarati", "native_name": "ગુજરાતી", "script": "Gujarati"},
    {"code": "bn", "name": "Bengali", "native_name": "বাংলা", "script": "Bengali"},
    {"code": "ta", "name": "Tamil", "native_name": "தமிழ்", "script": "Tamil"},
    {"code": "te", "name": "Telugu", "native_name": "తెలుగు", "script": "Telugu"},
    {"code": "kn", "name": "Kannada", "native_name": "ಕನ್ನಡ", "script": "Kannada"},
    {"code": "ml", "name": "Malayalam", "native_name": "മലയാളം", "script": "Malayalam"},
    {"code": "pa", "name": "Punjabi", "native_name": "ਪੰਜਾਬੀ", "script": "Gurmukhi"},
    {"code": "or", "name": "Odia", "native_name": "ଓଡ଼ିଆ", "script": "Odia"},
    {"code": "as", "name": "Assamese", "native_name": "অসমীয়া", "script": "Bengali"},
]

LANGUAGE_CODES: tuple[str, ...] = tuple(item["code"] for item in SUPPORTED_LANGUAGES)
_LANGUAGE_BY_CODE: dict[str, dict[str, str]] = {
    item["code"]: item for item in SUPPORTED_LANGUAGES
}

# Zero-codepoints for supported Indian scripts so user-entered regional digits
# can be parsed accurately into standard numeric values.
_REGIONAL_DIGIT_ZERO_POINTS: tuple[int, ...] = (
    0x0966,  # Devanagari (Hindi, Marathi)
    0x09E6,  # Bengali / Assamese
    0x0A66,  # Gurmukhi (Punjabi)
    0x0AE6,  # Gujarati
    0x0B66,  # Odia
    0x0BE6,  # Tamil
    0x0C66,  # Telugu
    0x0CE6,  # Kannada
    0x0D66,  # Malayalam
    0x0660,  # Arabic-Indic
    0x06F0,  # Extended Arabic-Indic
)

_DIGIT_TRANSLATION_TABLE: dict[int, str] = {
    zero + offset: str(offset)
    for zero in _REGIONAL_DIGIT_ZERO_POINTS
    for offset in range(10)
}


def normalize_language_code(lang: str | None) -> str:
    """Return a supported two-letter language code, defaulting to English."""
    if not lang or not isinstance(lang, str):
        return DEFAULT_LANGUAGE
    cleaned = lang.strip().lower().replace("_", "-")
    base = cleaned.split("-", 1)[0]
    if base in _LANGUAGE_BY_CODE:
        return base
    return DEFAULT_LANGUAGE


def get_language_info(lang: str | None) -> dict[str, str]:
    """Return metadata for a supported language code."""
    code = normalize_language_code(lang)
    return _LANGUAGE_BY_CODE[code]


def format_language_option(code: str) -> str:
    """Format a user-friendly label for the language selector."""
    info = get_language_info(code)
    if info["code"] == "en":
        return info["native_name"]
    return f"{info['native_name']} ({info['name']})"


@lru_cache(maxsize=32)
def load_translations(lang: str) -> dict[str, Any]:
    """Load and cache the JSON translation bundle for a language code."""
    code = normalize_language_code(lang)
    locale_path = LOCALES_DIR / f"{code}.json"
    if not locale_path.is_file():
        if code != DEFAULT_LANGUAGE:
            return load_translations(DEFAULT_LANGUAGE)
        return {}
    with locale_path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        return {}
    return data


def clear_translation_cache() -> None:
    """Clear the cached locale dictionaries (useful in tests)."""
    load_translations.cache_clear()


def _lookup_nested(mapping: dict[str, Any], key: str) -> Any:
    """Traverse a nested dictionary using a dot-separated key."""
    current: Any = mapping
    for part in key.split("."):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def t(key: str, lang: str | None = DEFAULT_LANGUAGE, **kwargs: Any) -> str:
    """Translate a dot-notation key into ``lang`` with English fallback.

    Any keyword arguments are interpolated with ``str.format``. If a key is
    missing in ``lang``, the English bundle is checked next, and finally the
    raw key is returned.
    """
    code = normalize_language_code(lang)
    value = _lookup_nested(load_translations(code), key)

    if value is None and code != DEFAULT_LANGUAGE:
        value = _lookup_nested(load_translations(DEFAULT_LANGUAGE), key)

    if value is None:
        return key

    if not isinstance(value, str):
        return str(value)

    format_kwargs = {"lang": code, **kwargs}
    try:
        return value.format(**format_kwargs)
    except (KeyError, ValueError, IndexError):
        return value


def get_translation_section(key: str, lang: str | None = DEFAULT_LANGUAGE) -> Any:
    """Return a structured translation value (dict or list) with English fallback."""
    code = normalize_language_code(lang)
    value = _lookup_nested(load_translations(code), key)
    if value is None and code != DEFAULT_LANGUAGE:
        value = _lookup_nested(load_translations(DEFAULT_LANGUAGE), key)
    return value


def flatten_translation_keys(data: dict[str, Any], prefix: str = "") -> set[str]:
    """Return all leaf dot-keys present in a locale dictionary."""
    keys: set[str] = set()
    for k, v in data.items():
        full_key = f"{prefix}.{k}" if prefix else str(k)
        if isinstance(v, dict):
            keys.update(flatten_translation_keys(v, full_key))
        else:
            keys.add(full_key)
    return keys


def get_missing_keys(lang: str) -> set[str]:
    """Return leaf keys present in English that are missing in ``lang``."""
    en_keys = flatten_translation_keys(load_translations(DEFAULT_LANGUAGE))
    target_keys = flatten_translation_keys(load_translations(lang))
    return en_keys - target_keys


def normalize_regional_digits(text: str) -> str:
    """Convert Indian regional script numerals into ASCII digits 0-9."""
    if not isinstance(text, str):
        return str(text)
    return text.translate(_DIGIT_TRANSLATION_TABLE)


def parse_localized_number(raw_text: str) -> Decimal | None:
    """Parse a user-entered number that may contain regional digits, commas, or ₹.

    Returns ``None`` if no valid numeric value can be parsed.
    """
    if raw_text is None:
        return None
    normalized = normalize_regional_digits(str(raw_text)).strip()
    if not normalized:
        return None
    cleaned = re.sub(r"[₹,\s]|(?:rs\.?|inr)", "", normalized, flags=re.IGNORECASE)
    cleaned = cleaned.rstrip("%")
    if not cleaned:
        return None
    try:
        return Decimal(cleaned)
    except (InvalidOperation, ValueError):
        return None


def format_localized_datetime(dt: datetime, lang: str | None = DEFAULT_LANGUAGE) -> str:
    """Format a datetime with localized month names while keeping exact numerals."""
    months = get_translation_section("months", lang)
    month_name = (
        months[dt.month - 1]
        if isinstance(months, list) and len(months) == 12
        else dt.strftime("%B")
    )
    time_part = dt.strftime("%I:%M %p")
    return f"{dt.day:02d} {month_name} {dt.year}, {time_part}"
