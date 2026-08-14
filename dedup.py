"""
Duplicate detection across business name, phone, website, and address.

Strategy (a record is a duplicate of an existing one if ANY of these hold):
  1. Same normalized phone number.
  2. Same normalized website domain.
  3. Same normalized full address AND fuzzy-similar business name.
  4. Very high fuzzy name similarity (>= threshold) within the same
     area+category (guards against near-identical listings with no
     phone/website on record).
"""

from difflib import SequenceMatcher
from typing import List, Optional

from .models import BusinessRecord
from .normalize import normalize_name, normalize_phone, normalize_address, extract_domain
from . import config


def _name_similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


def find_duplicate(
    candidate: BusinessRecord, existing: List[BusinessRecord]
) -> Optional[BusinessRecord]:
    cand_name = normalize_name(candidate.business_name)
    cand_phone = normalize_phone(candidate.phone)
    cand_domain = extract_domain(candidate.website)
    cand_addr = normalize_address(candidate.full_address)

    for rec in existing:
        rec_name = normalize_name(rec.business_name)
        rec_phone = normalize_phone(rec.phone)
        rec_domain = extract_domain(rec.website)
        rec_addr = normalize_address(rec.full_address)

        if cand_phone and rec_phone and cand_phone == rec_phone:
            return rec

        if cand_domain and rec_domain and cand_domain == rec_domain:
            return rec

        if cand_addr and rec_addr and cand_addr == rec_addr:
            if _name_similarity(cand_name, rec_name) >= 0.6:
                return rec

        same_area_category = (
            candidate.area.lower() == rec.area.lower()
            and candidate.category.lower() == rec.category.lower()
        )
        if same_area_category and _name_similarity(cand_name, rec_name) >= (
            config.DEDUP_NAME_SIMILARITY_THRESHOLD
        ):
            return rec

    return None


def dedupe_batch(records: List[BusinessRecord]) -> List[BusinessRecord]:
    """Dedupe within a single freshly-collected batch."""
    unique: List[BusinessRecord] = []
    for rec in records:
        if find_duplicate(rec, unique) is None:
            unique.append(rec)
    return unique
