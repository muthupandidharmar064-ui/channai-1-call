"""
Central configuration: Chennai-area locality list, category synonym
mapping, and runtime settings. Extend these lists to cover more areas
or categories later — nothing else in the codebase needs to change.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# --------------------------------------------------------------------
# Chennai-region localities the collector recognizes out of the box.
# Add more any time — this is the only place you need to touch.
# --------------------------------------------------------------------
CHENNAI_AREAS = [
    "Tambaram", "Chromepet", "Pallavaram", "Velachery", "Guduvanchery",
    "Potheri", "Urapakkam", "Vandalur", "Chengalpattu", "Selaiyur",
    "Medavakkam", "Sholinganallur", "OMR", "Tharamani", "Adyar",
    "T Nagar", "Anna Nagar", "Porur", "Ambattur", "Avadi",
    "Kelambakkam", "Perungudi", "Guindy", "Mylapore", "Nungambakkam",
    "Chetpet", "Egmore", "Perambur", "Madipakkam", "Kovilambakkam",
    "Kanchipuram", "Maraimalai Nagar",
]

# --------------------------------------------------------------------
# Free-text category -> normalized category + Google Places "type"/
# keyword hint. Add new business types here as needed.
# --------------------------------------------------------------------
CATEGORY_MAP = {
    "bakery": {"label": "Bakery", "keyword": "bakery"},
    "bakeries": {"label": "Bakery", "keyword": "bakery"},
    "mobile shop": {"label": "Mobile Phone Store", "keyword": "mobile phone shop"},
    "mobile shops": {"label": "Mobile Phone Store", "keyword": "mobile phone shop"},
    "mobile store": {"label": "Mobile Phone Store", "keyword": "mobile phone shop"},
    "computer shop": {"label": "Computer Store", "keyword": "computer shop"},
    "computer shops": {"label": "Computer Store", "keyword": "computer shop"},
    "mechanic": {"label": "Vehicle Mechanic", "keyword": "vehicle mechanic"},
    "mechanics": {"label": "Vehicle Mechanic", "keyword": "vehicle mechanic"},
    "clothing store": {"label": "Clothing Store", "keyword": "clothing store"},
    "clothing stores": {"label": "Clothing Store", "keyword": "clothing store"},
    "salon": {"label": "Salon", "keyword": "salon"},
    "salons": {"label": "Salon", "keyword": "hair salon"},
    "restaurant": {"label": "Restaurant", "keyword": "restaurant"},
    "restaurants": {"label": "Restaurant", "keyword": "restaurant"},
    "pharmacy": {"label": "Pharmacy", "keyword": "pharmacy"},
    "pharmacies": {"label": "Pharmacy", "keyword": "pharmacy"},
    "grocery store": {"label": "Grocery Store", "keyword": "grocery store"},
    "grocery stores": {"label": "Grocery Store", "keyword": "grocery store"},
    "electronics shop": {"label": "Electronics Store", "keyword": "electronics shop"},
    "electronics shops": {"label": "Electronics Store", "keyword": "electronics shop"},
    "hardware store": {"label": "Hardware Store", "keyword": "hardware store"},
    "hardware stores": {"label": "Hardware Store", "keyword": "hardware store"},
}

DEFAULT_CITY = "Chennai"

# --------------------------------------------------------------------
# Source / runtime settings
# --------------------------------------------------------------------
GOOGLE_PLACES_API_KEY = os.getenv("GOOGLE_PLACES_API_KEY", "")

# Per-source minimum delay between outbound requests (seconds).
RATE_LIMIT_SECONDS = float(os.getenv("RATE_LIMIT_SECONDS", "1.5"))

# HTTP request timeout (seconds).
REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "10"))

# Retry attempts for transient failures.
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))

# Storage locations.
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
JSONL_PATH = os.path.join(DATA_DIR, "businesses.jsonl")
LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")

# Fuzzy-match threshold (0-1) for name-similarity dedup.
DEDUP_NAME_SIMILARITY_THRESHOLD = float(os.getenv("DEDUP_NAME_SIMILARITY_THRESHOLD", "0.90"))
