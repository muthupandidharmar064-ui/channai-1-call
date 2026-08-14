"""
collector.py — the orchestrator.

Turns a free-text query like "mobile shops in Tambaram, Chennai" into
normalized (category, area, city), runs it through every registered
source, deduplicates against both the current batch and everything
already stored, and persists the new unique records.
"""

import re
import logging
from typing import List, Optional, Tuple

from . import config
from .models import BusinessRecord
from .dedup import dedupe_batch, find_duplicate
from .storage import append_records, load_all
from .logger_setup import setup_logging
from .sources.google_places_source import GooglePlacesSource
from .sources.generic_html_source import GenericHTMLSource

logger = setup_logging()

# Register active sources here. Add more as you build/enable them.
SOURCE_REGISTRY = [
    GooglePlacesSource(),
    # GenericHTMLSource(),  # inert template — configure before enabling
]

_QUERY_PATTERN = re.compile(
    r"^\s*(?P<category>.+?)\s+in\s+(?P<area>.+?)(?:\s*,\s*(?P<city>.+))?\s*$",
    re.IGNORECASE,
)


def parse_query(query: str) -> Tuple[str, str, str]:
    """
    Parse "<category> in <area>[, <city>]" into
    (category_keyword, area, city). Defaults city to Chennai.
    Raises ValueError if the query doesn't match the expected shape.
    """
    match = _QUERY_PATTERN.match(query)
    if not match:
        raise ValueError(
            f"Could not parse query {query!r}. Expected format: "
            f"'<business type> in <area>[, <city>]'."
        )

    category_raw = match.group("category").strip().lower()
    area_raw = match.group("area").strip()
    city_raw = (match.group("city") or config.DEFAULT_CITY).strip()

    category_info = config.CATEGORY_MAP.get(category_raw)
    if not category_info:
        # Fall back gracefully: use the raw text as both keyword and label
        # so new categories work immediately without editing config.py.
        logger.info("Category %r not in CATEGORY_MAP — using raw text as-is.", category_raw)
        category_info = {"label": category_raw.title(), "keyword": category_raw}

    # Best-effort area normalization against known list (case-insensitive
    # match); unrecognized areas are still accepted as free text so you
    # aren't blocked while CHENNAI_AREAS is incomplete.
    area_match = next(
        (a for a in config.CHENNAI_AREAS if a.lower() == area_raw.lower()), None
    )
    area = area_match or area_raw

    return category_info["keyword"], category_info["label"], area, city_raw


def collect(query: str, max_results: int = 20,
            sources: Optional[List] = None) -> List[BusinessRecord]:
    """
    Run a full collection for one query string across all (or given)
    sources, dedupe, persist, and return the newly-added records.
    """
    keyword, label, area, city = parse_query(query)
    active_sources = sources if sources is not None else SOURCE_REGISTRY

    logger.info("Collecting: category=%r area=%r city=%r via %d source(s)",
                label, area, city, len(active_sources))

    all_new: List[BusinessRecord] = []
    for source in active_sources:
        try:
            results = source.search(keyword, label, area, city, max_results)
        except Exception as exc:  # noqa: BLE001 — one bad source shouldn't kill the run
            logger.exception("Source %s failed: %s", getattr(source, "name", "?"), exc)
            continue
        all_new.extend(results)

    # Dedupe within this batch first.
    unique_batch = dedupe_batch(all_new)

    # Then dedupe against everything already stored.
    existing = load_all()
    truly_new: List[BusinessRecord] = []
    for rec in unique_batch:
        if find_duplicate(rec, existing) is None:
            truly_new.append(rec)
            existing.append(rec)  # so later items in this batch see it too
        else:
            logger.debug("Skipping duplicate: %s", rec.business_name)

    if truly_new:
        append_records(truly_new)
        logger.info("Stored %d new record(s) for query %r", len(truly_new), query)
    else:
        logger.info("No new unique records for query %r", query)

    return truly_new
