"""
Storage layer: appends collected records to a JSONL file (one JSON
object per line — easy to stream, grep, and load incrementally) and
provides read-back helpers for dedup-against-history and the API.
"""

import json
import os
import threading
from typing import List, Optional

from . import config
from .models import BusinessRecord

_lock = threading.Lock()


def ensure_storage():
    os.makedirs(config.DATA_DIR, exist_ok=True)
    if not os.path.exists(config.JSONL_PATH):
        open(config.JSONL_PATH, "a").close()


def load_all() -> List[BusinessRecord]:
    ensure_storage()
    records = []
    with open(config.JSONL_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            records.append(BusinessRecord(**data))
    return records


def append_records(records: List[BusinessRecord]):
    ensure_storage()
    with _lock:
        with open(config.JSONL_PATH, "a", encoding="utf-8") as f:
            for rec in records:
                f.write(json.dumps(rec.to_dict(), ensure_ascii=False) + "\n")


def query(
    category: Optional[str] = None,
    area: Optional[str] = None,
    city: Optional[str] = None,
) -> List[BusinessRecord]:
    records = load_all()
    if category:
        records = [r for r in records if r.category.lower() == category.lower()]
    if area:
        records = [r for r in records if r.area.lower() == area.lower()]
    if city:
        records = [r for r in records if r.city.lower() == city.lower()]
    return records


def export_json(path: str, records: Optional[List[BusinessRecord]] = None):
    """Export current (or given) records as a single pretty JSON array."""
    records = records if records is not None else load_all()
    with open(path, "w", encoding="utf-8") as f:
        json.dump([r.to_dict() for r in records], f, ensure_ascii=False, indent=2)
