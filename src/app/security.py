import hashlib
from datetime import datetime, timedelta
from fastapi import Request, HTTPException, Security, status
from fastapi.security.api_key import APIKeyHeader
from sqlalchemy import select, delete
from .config import settings
from .database import AsyncSessionLocal, ThreatFeed # We'll repurpose ThreatFeed or add RateLimit table if needed

# Let's add the RateLimit table to database.py first if it's missing, 
# but for now let's assume we can add it here or use a generic one.
from .database import Base, mapped_column, Mapped, String, Integer, DateTime, func

class RateLimitEntry(Base):
    __tablename__ = "rate_limits"
    identifier: Mapped[str] = mapped_column(String, primary_key=True)
    request_count: Mapped[int] = mapped_column(Integer, default=0)
    window_start: Mapped[datetime] = mapped_column(DateTime, default=func.now())

API_KEY_NAME = "X-API-KEY"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# Fixed Window Rate Limit: 100 requests per hour
RATE_LIMIT_WINDOW = 3600 # 1 hour
RATE_LIMIT_MAX = 100

async def validate_api_key(request: Request, api_key: str = Security(api_key_header)):
    master_key = getattr(settings, "MASTER_API_KEY", "ioc-bot-dev-key")
    if api_key == master_key:
        return True
    if not api_key:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="API Key missing")
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid API Key")

async def check_rate_limit(request: Request):
    identifier = request.client.host
    api_key = request.headers.get(API_KEY_NAME)
    if api_key:
        identifier = hashlib.sha256(api_key.encode()).hexdigest()[:16]

    now = datetime.utcnow()
    window_start_limit = now - timedelta(seconds=RATE_LIMIT_WINDOW)

    async with AsyncSessionLocal() as session:
        # 1. Clean up old windows
        await session.execute(
            delete(RateLimitEntry).where(RateLimitEntry.window_start < window_start_limit)
        )
        
        # 2. Get current usage
        result = await session.execute(
            select(RateLimitEntry).where(RateLimitEntry.identifier == identifier)
        )
        entry = result.scalar_one_or_none()
        
        if entry:
            if entry.request_count >= RATE_LIMIT_MAX:
                await session.commit()
                raise HTTPException(status_code=429, detail="Rate limit exceeded. Try again later.")
            entry.request_count += 1
        else:
            entry = RateLimitEntry(identifier=identifier, request_count=1, window_start=now)
            session.add(entry)
            
        await session.commit()

    return True
