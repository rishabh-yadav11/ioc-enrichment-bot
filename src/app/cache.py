import json
from datetime import datetime, timedelta
from typing import Optional, Any
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from .models import EnrichmentRecord
from .config import settings
from .database import CacheEntry, AsyncSessionLocal

class Cache:
    def __init__(self, session_factory=AsyncSessionLocal):
        self.session_factory = session_factory

    async def get(self, observable: str) -> Optional[EnrichmentRecord]:
        async with self.session_factory() as session:
            result = await session.execute(
                select(CacheEntry).where(CacheEntry.observable == observable)
            )
            entry = result.scalar_one_or_none()
            
            if entry:
                if entry.fetched_at_utc > datetime.utcnow() - timedelta(hours=settings.TTL_HOURS):
                    record = EnrichmentRecord(**json.loads(entry.data))
                    if record.history: record.history.cached = True
                    return record
                else:
                    # Expired entry, delete it
                    await session.delete(entry)
                    await session.commit()
        return None

    async def set(self, record: EnrichmentRecord):
        async with self.session_factory() as session:
            data_str = record.model_dump_json()
            entry = CacheEntry(
                observable=record.observable,
                observable_type=record.observable_type,
                data=data_str,
                fetched_at_utc=datetime.utcnow()
            )
            await session.merge(entry) # INSERT OR REPLACE
            await session.commit()

# Local singleton
cache = Cache()
