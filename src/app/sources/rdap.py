from typing import Dict, Any
from .base import BaseSource
from ..models import SourceResult, ObservableType
from .mock_data import MOCK_RECORDS
from ..config import settings
import httpx
from datetime import datetime

class RDAPSource(BaseSource):
    def __init__(self, name: str = "rdap", timeout: int = 5, quality_weight: float = 0.8):
        super().__init__(name, timeout, quality_weight)

    def supports(self, observable_type: ObservableType) -> bool:
        return observable_type in [ObservableType.IP, ObservableType.DOMAIN]

    async def enrich(self, observable: str, observable_type: ObservableType) -> SourceResult:
        if settings.MOCK_MODE:
            mock_data = MOCK_RECORDS.get(observable, {}).get(self.name, {})
            return SourceResult(
                source=self.name,
                raw_summary=f"Mock RDAP for {observable}",
                data=mock_data,
                quality_weight=self.quality_weight
            )
        
        # Real implementation would go here (e.g., query RDAP API)
        return SourceResult(
            source=self.name,
            status="error",
            raw_summary="Real RDAP not yet implemented",
            quality_weight=self.quality_weight
        )
