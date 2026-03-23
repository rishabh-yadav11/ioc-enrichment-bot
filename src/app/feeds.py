import httpx
import asyncio
from datetime import datetime
from typing import List, Any
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from .database import ThreatFeed, AsyncSessionLocal, engine, Base
from .config import settings

# A list of high-quality, free OSINT feeds
FREE_FEEDS = [
    "https://raw.githubusercontent.com/firehol/blocklist-ipsets/master/stopforumspam_7d.ipset",
    "https://rules.emergingthreats.net/blockrules/compromised-ips.txt",
    "https://raw.githubusercontent.com/stamparm/ipsum/master/ipsum.txt"
]

class FeedManager:
    def __init__(self, session_factory=AsyncSessionLocal):
        self.session_factory = session_factory

    async def initialize_tables(self):
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def update_feeds(self):
        """Download and ingest free threat feeds into the local database."""
        async with httpx.AsyncClient() as client:
            for url in FREE_FEEDS:
                try:
                    resp = await client.get(url, timeout=30)
                    if resp.status_code == 200:
                        lines = resp.text.splitlines()
                        # Filter out comments and empty lines
                        indicators = [l.strip() for l in lines if l and not l.startswith("#")]
                        await self._ingest_indicators(indicators, url.split("/")[-1])
                except Exception as e:
                    print(f"Error updating feed {url}: {e}")

    async def _ingest_indicators(self, indicators: List[str], feed_name: str):
        async with self.session_factory() as session:
            # For simplicity, we merge each indicator (slow for huge lists but safe)
            # A more advanced version would use bulk INSERT statements
            for ind in indicators:
                entry = ThreatFeed(
                    indicator=ind,
                    feed_name=feed_name,
                    added_at=datetime.utcnow()
                )
                await session.merge(entry)
            await session.commit()

    async def check_indicator(self, indicator: str) -> List[str]:
        """Check if an indicator exists in our threat feeds."""
        async with self.session_factory() as session:
            result = await session.execute(
                select(ThreatFeed.feed_name).where(ThreatFeed.indicator == indicator)
            )
            return [r[0] for r in result.all()]
