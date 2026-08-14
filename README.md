# Chennai Business Collector

Modular business-information collection module for queries like
`"mobile shops in Tambaram, Chennai"`. Designed to plug into your
existing website's backend via a small FastAPI service.

## What it does

- Parses queries of the form `<business type> in <area>[, <city>]`
- Collects public listing data: name, category, area, city, address,
  phone, email (if available), website, publicly-listed owner name
  (only if explicitly published as business info), social/profile
  links, map link, hours, services, source URL, collection date, and
  a verification status.
- Deduplicates on name, phone, website, and address (fuzzy + exact
  matching — see `dedup.py`).
- Normalizes phone numbers (E.164 / +91), names, and addresses.
- Stores results as JSONL (`data/businesses.jsonl`) and serves them
  through a REST API your site can call.
- Retries transient failures, rate-limits outbound requests, and logs
  everything to `logs/collector.log`.

## Compliance model (read this)

- **Primary source is the official Google Places API**, not scraping.
  This is the most reliable way to get exactly this kind of public
  listing data without touching CAPTCHAs, logins, paywalls, or
  robots.txt at all — Google's API is the sanctioned access path.
- A **template** for adding an HTML-based source is included
  (`sources/generic_html_source.py`) but is **disabled by default**.
  It enforces a robots.txt check on every URL before fetching and
  will never attempt to defeat CAPTCHAs or anti-bot measures — that's
  intentionally absent from the codebase. Before enabling it against
  any specific directory, check that site's Terms of Service, not
  just robots.txt; some sites disallow scraping in their ToS even
  where robots.txt is silent. This is on you to verify per site.
- Fields like `owner_name` are only ever populated from data a source
  explicitly returns as public business information (e.g. "Proprietor:
  ..." on a listing) — nothing here infers or looks up personal
  details.

## Setup

```bash
cd chennai_biz_scraper
pip install -r requirements.txt
cp .env.example .env
# edit .env and add GOOGLE_PLACES_API_KEY
```

## Run the API

```bash
uvicorn chennai_biz_scraper.api_server:app --host 0.0.0.0 --port 8000
```

### Trigger a collection

```bash
curl -X POST http://localhost:8000/api/collect \
  -H "Content-Type: application/json" \
  -d '{"query": "mobile shops in Tambaram, Chennai", "max_results": 20}'
```

### Query stored results (what your website's backend calls)

```bash
curl "http://localhost:8000/api/businesses?category=Mobile%20Phone%20Store&area=Tambaram"
```

### Export raw JSONL

```bash
curl http://localhost:8000/api/businesses/export.jsonl -o businesses.jsonl
```

## Use as a library (no HTTP hop)

```python
from chennai_biz_scraper.collector import collect

new_records = collect("bakeries in Chromepet, Chennai", max_results=15)
for r in new_records:
    print(r.business_name, r.phone, r.verification_status)
```

## Extending

- **New Chennai area**: add it to `CHENNAI_AREAS` in `config.py`.
- **New business category**: add an entry to `CATEGORY_MAP` in
  `config.py` (unrecognized categories still work — they just skip
  the label/keyword normalization).
- **New data source**: subclass `sources/base.py:BaseSource`,
  implement `search()`, register the instance in
  `collector.py:SOURCE_REGISTRY`.

## Record schema

See `models.py:BusinessRecord`. Every record includes `source_url`,
`date_collected`, and `verification_status` (`verified` / `partial`
/ `unverified`, based on how much corroborating public data was
found — not a claim of ground-truth accuracy).

## Notes on data quality

- Missing fields are stored as `null`/empty, never guessed.
- `verification_status` is a completeness heuristic only.
- Re-running the same query is safe — duplicates are filtered against
  both the new batch and everything already stored.
