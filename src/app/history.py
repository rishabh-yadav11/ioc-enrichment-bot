import uuid
import json
from datetime import datetime
from typing import List, Optional, Any
from sqlalchemy import select, desc
from .models import EnrichmentRecord, HistoryInfo
from .database import HistoryEntry, AsyncSessionLocal

class History:
    def __init__(self, session_factory=AsyncSessionLocal):
        self.session_factory = session_factory

    async def add(self, record: EnrichmentRecord) -> EnrichmentRecord:
        history_id = str(uuid.uuid4())
        record.history = HistoryInfo(history_id=history_id)
        
        async with self.session_factory() as session:
            entry = HistoryEntry(
                id=history_id,
                lookup_time_utc=record.lookup_time_utc,
                observable=record.observable,
                observable_type=record.observable_type,
                valid=record.valid,
                risk_tag=record.risk_tag,
                confidence_score=record.confidence_score,
                summary=record.summary,
                full_record=record.model_dump_json()
            )
            session.add(entry)
            await session.commit()
        return record

    async def list_all(self, limit: int = 50) -> List[dict]:
        async with self.session_factory() as session:
            result = await session.execute(
                select(HistoryEntry)
                .order_by(desc(HistoryEntry.lookup_time_utc))
                .limit(limit)
            )
            rows = result.scalars().all()
            return [
                {
                    "id": row.id,
                    "lookup_time_utc": row.lookup_time_utc.isoformat(),
                    "observable": row.observable,
                    "observable_type": row.observable_type,
                    "risk_tag": row.risk_tag,
                    "confidence_score": row.confidence_score
                }
                for row in rows
            ]

    async def get_record(self, history_id: str) -> Optional[EnrichmentRecord]:
        async with self.session_factory() as session:
            result = await session.execute(
                select(HistoryEntry).where(HistoryEntry.id == history_id)
            )
            entry = result.scalar_one_or_none()
            if entry:
                return EnrichmentRecord(**json.loads(entry.full_record))
        return None

# Local singleton
history = History()
