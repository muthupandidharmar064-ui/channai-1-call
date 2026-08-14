"""
Normalization utilities used both for cleaning fields before storage
and for generating dedup keys.
"""

import re
from typing import Optional

try:
    import phonenumbers
    _HAS_PHONENUMBERS = True
except ImportError:
    _HAS_PHONENUMBERS = False

_LEGAL_SUFFIXES = re.compile(
    r"\b(pvt\.?\s*ltd\.?|private\s+limited|llp|inc\.?|co\.?|enterprises|"
    r"traders|stores?|shop)\b",
    re.IGNORECASE,
)
_WS = re.compile(r"\s+")
_PUNCT = re.compile(r"[^\w\s]")


def normalize_name(name: str) -> str:
    if not name:
        return ""
    n = name.lower().strip()
    n = _PUNCT.sub(" ", n)
    n = _LEGAL_SUFFIXES.sub("", n)
    n = _WS.sub(" ", n).strip()
    return n


def normalize_phone(phone: Optional[str], region: str = "IN") -> Optional[str]:
    if not phone:
        return None
    digits_only = re.sub(r"[^\d+]", "", phone)
    if not digits_only:
        return None

    if _HAS_PHONENUMBERS:
        try:
            parsed = phonenumbers.parse(digits_only, region)
            if phonenumbers.is_possible_number(parsed):
                return phonenumbers.format_number(
                    parsed, phonenumbers.PhoneNumberFormat.E164
                )
        except phonenumbers.NumberParseException:
            pass

    # Fallback: strip to bare digits, assume India if 10-digit local number.
    bare = re.sub(r"\D", "", digits_only)
    if len(bare) == 10:
        return f"+91{bare}"
    if len(bare) == 12 and bare.startswith("91"):
        return f"+{bare}"
    return bare or None


def normalize_address(address: Optional[str]) -> str:
    if not address:
        return ""
    a = address.lower().strip()
    a = _PUNCT.sub(" ", a)
    a = _WS.sub(" ", a).strip()
    return a


def normalize_website(url: Optional[str]) -> Optional[str]:
    if not url:
        return None
    u = url.strip().lower()
    u = re.sub(r"^https?://", "", u)
    u = re.sub(r"^www\.", "", u)
    u = u.rstrip("/")
    return u or None


def extract_domain(url: Optional[str]) -> Optional[str]:
    norm = normalize_website(url)
    if not norm:
        return None
    return norm.split("/")[0]
