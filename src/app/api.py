from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional, Any
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from .models import EnrichmentRecord
from .enrichment import enrich_observable_core
from .history import History
from .cache import Cache
from .security import validate_api_key, check_rate_limit
from .database import get_db

app = FastAPI(
    title="IOC Enrichment Bot API",
    description="REST API for enriching IPs, Domains, and Hashes with built-in security.",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

class HistoryItem(BaseModel):
    id: str
    lookup_time_utc: str
    observable: str
    observable_type: str
    risk_tag: str
    confidence_score: float

@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "ok", "message": "IOC Enrichment Bot API is running and secured."}

@app.get("/api/v1/enrich/{observable}", 
         response_model=EnrichmentRecord, 
         tags=["Enrichment"],
         dependencies=[Depends(validate_api_key), Depends(check_rate_limit)])
async def api_enrich(observable: str, use_cache: bool = True, db: AsyncSession = Depends(get_db)):
    """
    Enrich a single observable. Requires X-API-KEY header.
    """
    try:
        record = await enrich_observable_core(
            observable, 
            use_cache=use_cache,
            db_session=db
        )
        return record
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/history", 
         response_model=List[HistoryItem], 
         tags=["History"],
         dependencies=[Depends(validate_api_key)])
async def api_history(limit: int = 50, db: AsyncSession = Depends(get_db)):
    """
    Retrieve investigation history.
    """
    h = History(session_factory=lambda: db)
    records = await h.list_all(limit=limit)
    return records

@app.get("/api/v1/history/{history_id}", 
         response_model=EnrichmentRecord, 
         tags=["History"],
         dependencies=[Depends(validate_api_key)])
async def api_history_item(history_id: str, db: AsyncSession = Depends(get_db)):
    """
    Retrieve full record from history.
    """
    h = History(session_factory=lambda: db)
    record = await h.get_record(history_id)
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    return record
