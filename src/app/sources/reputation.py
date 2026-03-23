import httpx
import asyncio
from typing import Dict, Any, List
from .base import BaseSource
from ..models import SourceResult, ObservableType
from .mock_data import MOCK_RECORDS
from ..config import settings
from ..feeds import FeedManager

class ReputationSource(BaseSource):
    def __init__(self, name: str = "reputation", timeout: int = 15, quality_weight: float = 1.0, db_session: Any = None):
        super().__init__(name, timeout, quality_weight)
        # Use provided session or create a default session factory if needed
        from ..database import AsyncSessionLocal
        self.session_factory = lambda: db_session if db_session else AsyncSessionLocal()
        # FeedManager will be used inside enrich

    async def enrich(self, observable: str, observable_type: ObservableType) -> SourceResult:
        if settings.MOCK_MODE:
            mock_data = MOCK_RECORDS.get(observable, {}).get(self.name, {})
            return SourceResult(source=self.name, data=mock_data, quality_weight=self.quality_weight)
        
        # Check against local feeds
        manager = FeedManager(session_factory=self.session_factory)
        feed_matches = await manager.check_indicator(observable)
        
        verdict = "benign"
        if feed_matches:
            verdict = "malicious" if len(feed_matches) > 1 else "suspicious"
            
        standard_reputation = {
            "score": f"{len(feed_matches)} feeds",
            "verdict": verdict,
            "sources_checked": ["In-House OSINT Engine"],
            "blacklists": feed_matches,
            "feed_matches": feed_matches
        }
        
        # Mock attribution for in-house demo if matches found
        attribution = {}
        if "EmotetFeed" in feed_matches or "compromised-ips.txt" in feed_matches:
            attribution = {
                "actors": ["TA542"],
                "malware_families": ["Emotet"],
                "threat_types": ["Botnet"]
            }

        return SourceResult(
            source=self.name,
            data=standard_reputation,
            quality_weight=self.quality_weight,
            raw_summary=f"Checked against in-house threat feeds. Matches: {', '.join(feed_matches) if feed_matches else 'None'}",
            attribution=attribution
        )
