"""
Canonical business record schema. Every source adapter must produce
records in this shape so downstream dedup/storage/API code stays
source-agnostic.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Optional, List
import hashlib


@dataclass
class BusinessRecord:
    business_name: str
    category: str
    area: str
    city: str
    full_address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    owner_name: Optional[str] = None          # only if explicitly published as biz info
    social_links: List[str] = field(default_factory=list)
    map_link: Optional[str] = None
    opening_hours: Optional[str] = None
    services: List[str] = field(default_factory=list)
    source_url: str = ""
    source_name: str = ""                      # e.g. "google_places"
    date_collected: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    verification_status: str = "unverified"     # verified / partial / unverified
    record_id: str = ""                         # stable hash, set by dedup module

    def to_dict(self) -> dict:
        return asdict(self)

    def compute_verification_status(self) -> str:
        """
        Heuristic completeness check — not a claim of ground-truth
        accuracy, just how much corroborating public data we have.
        """
        strong_fields = [self.full_address, self.phone]
        weak_fields = [self.website, self.map_link, self.opening_hours]

        strong_count = sum(bool(f) for f in strong_fields)
        weak_count = sum(bool(f) for f in weak_fields)

        if strong_count == 2 and weak_count >= 1:
            return "verified"
        if strong_count >= 1:
            return "partial"
        return "unverified"

    def content_fingerprint(self) -> str:
        """Stable hash used as record_id, independent of dedup logic."""
        raw = f"{self.business_name.lower().strip()}|{self.phone or ''}|{self.website or ''}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]
