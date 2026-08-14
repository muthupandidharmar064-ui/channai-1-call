"""
FastAPI layer your existing website's backend can call directly, or
you can reverse-proxy this service and hit it from your frontend.

Run with:
    uvicorn chennai_biz_scraper.api_server:app --host 0.0.0.0 --port 8000

Endpoints:
    POST /api/collect        -> trigger a new collection run
    GET  /api/businesses      -> query stored, deduplicated results
    GET  /api/businesses/export.jsonl -> raw JSONL download
    GET  /api/health          -> health check
"""

import logging
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from . import config
from .collector import collect
from .storage import query as storage_query, ensure_storage
from .logger_setup import setup_logging

logger = setup_logging()
ensure_storage()

app = FastAPI(
    title="Chennai Business Collector API",
    version="1.0.0",
    description="Collects and serves public Chennai-area business listings.",
)

# Adjust to your actual frontend origin(s) in production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class CollectRequest(BaseModel):
    query: str = Field(..., examples=["mobile shops in Tambaram, Chennai"])
    max_results: int = Field(20, ge=1, le=100)


class CollectResponse(BaseModel):
    query: str
    new_records_count: int
    records: List[dict]


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/collect", response_model=CollectResponse)
def api_collect(payload: CollectRequest):
    try:
        new_records = collect(payload.query, max_results=payload.max_results)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        logger.exception("Unhandled error during collection")
        raise HTTPException(status_code=502, detail="Collection failed. See server logs.") from exc

    return CollectResponse(
        query=payload.query,
        new_records_count=len(new_records),
        records=[r.to_dict() for r in new_records],
    )


@app.get("/api/businesses")
def api_businesses(
    category: Optional[str] = Query(None),
    area: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    results = storage_query(category=category, area=area, city=city)
    total = len(results)
    page = results[offset: offset + limit]
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "results": [r.to_dict() for r in page],
    }


@app.get("/api/businesses/export.jsonl")
def export_jsonl():
    ensure_storage()
    return FileResponse(
        config.JSONL_PATH,
        media_type="application/jsonl",
        filename="businesses.jsonl",
    )
