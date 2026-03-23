from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from ..models import SourceResult, ObservableType
import httpx
from datetime import datetime

class BaseSource(ABC):
    def __init__(self, name: str, timeout: int = 10, quality_weight: float = 0.5):
        self.name = name
        self.timeout = timeout
        self.quality_weight = quality_weight

    @abstractmethod
    async def enrich(self, observable: str, observable_type: ObservableType) -> SourceResult:
        pass

    def supports(self, observable_type: ObservableType) -> bool:
        return True
