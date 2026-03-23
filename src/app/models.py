from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class ObservableType(str, Enum):
    IP = "ip"
    DOMAIN = "domain"
    HASH = "hash"
    URL = "url"
    UNKNOWN = "unknown"

class RiskTag(str, Enum):
    MALICIOUS = "malicious"
    SUSPICIOUS = "suspicious"
    BENIGN = "benign"
    INTERNAL_ASSET = "internal_asset"
    CDN = "cdn"
    SCANNER = "scanner"
    TOR_EXIT = "tor_exit"
    UNKNOWN = "unknown"

# Industry-Aligned: Recorded Future / Mandiant Style Scoring
class RiskRule(BaseModel):
    rule: str
    criticality: int # 1-4
    evidence: str

class RiskModel(BaseModel):
    score: int = Field(0, ge=0, le=100)
    criticality: str = "low"
    rules_triggered: List[RiskRule] = Field(default_factory=list)

# Industry-Aligned: VirusTotal v3 Style Stats
class AnalysisStats(BaseModel):
    malicious: int = 0
    suspicious: int = 0
    harmless: int = 0
    undetected: int = 0

# Industry-Aligned: CrowdStrike Style Attribution
class AttributionModel(BaseModel):
    actors: List[str] = Field(default_factory=list)
    malware_families: List[str] = Field(default_factory=list)
    threat_types: List[str] = Field(default_factory=list)

class OwnershipModel(BaseModel):
    org: str = ""
    whois_name: str = ""
    abuse_contact: str = ""
    registrar: str = ""
    created_at: str = ""
    updated_at: str = ""

class NetworkModel(BaseModel):
    ip: str = ""
    asn: str = ""
    asn_org: str = ""
    cidr: str = ""
    reverse_dns: str = ""
    dns_records: List[str] = Field(default_factory=list)
    nameservers: List[str] = Field(default_factory=list)

class GeoModel(BaseModel):
    country: str = ""
    region: str = ""
    city: str = ""
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class ReputationModel(BaseModel):
    score: str = ""
    verdict: str = "unknown"
    sources_checked: List[str] = Field(default_factory=list)
    blacklists: List[str] = Field(default_factory=list)
    feed_matches: List[str] = Field(default_factory=list)
    stats: AnalysisStats = Field(default_factory=AnalysisStats)

class RelatedIndicators(BaseModel):
    domains: List[str] = Field(default_factory=list)
    ips: List[str] = Field(default_factory=list)
    hashes: List[str] = Field(default_factory=list)

class SourceResult(BaseModel):
    source: str
    status: str = "ok"
    fetched_at_utc: datetime = Field(default_factory=datetime.utcnow)
    raw_summary: str = ""
    quality_weight: float = 0.5
    data: Dict[str, Any] = Field(default_factory=dict)
    related: Dict[str, List[str]] = Field(default_factory=lambda: {"domains": [], "ips": [], "hashes": []})
    attribution: Dict[str, Any] = Field(default_factory=dict)

class HistoryInfo(BaseModel):
    history_id: str
    cached: bool = False

class EnrichmentRecord(BaseModel):
    observable: str
    observable_type: ObservableType
    valid: bool = True
    deduplicated: bool = True
    lookup_time_utc: datetime = Field(default_factory=datetime.utcnow)
    risk_tag: RiskTag = RiskTag.UNKNOWN
    risk: RiskModel = Field(default_factory=RiskModel) # New: Advanced Scoring
    attribution: AttributionModel = Field(default_factory=AttributionModel) # New: Actors/Malware
    confidence_score: float = 0.0
    confidence_reason: str = ""
    summary: str = ""
    ownership: OwnershipModel = Field(default_factory=OwnershipModel)
    network: NetworkModel = Field(default_factory=NetworkModel)
    geo: GeoModel = Field(default_factory=GeoModel)
    reputation: ReputationModel = Field(default_factory=ReputationModel)
    related_indicators: RelatedIndicators = Field(default_factory=RelatedIndicators)
    tags: List[str] = Field(default_factory=list)
    analyst_note: str = ""
    source_results: List[SourceResult] = Field(default_factory=list)
    history: Optional[HistoryInfo] = None
