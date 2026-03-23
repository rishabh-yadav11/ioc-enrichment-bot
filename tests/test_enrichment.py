import pytest
import asyncio
from app.cli import enrich_observable
from app.models import RiskTag, ObservableType

@pytest.mark.asyncio
async def test_enrich_ip_google():
    record = await enrich_observable("8.8.8.8")
    assert record.observable == "8.8.8.8"
    assert record.observable_type == ObservableType.IP
    assert record.ownership.org == "Google LLC"
    assert record.network.asn == "AS15169"
    assert record.risk_tag == RiskTag.CDN  # Google ASN is in CDN list
    assert record.confidence_score > 0.5

@pytest.mark.asyncio
async def test_enrich_malicious_domain():
    record = await enrich_observable("bad-domain.xyz")
    assert record.risk_tag == RiskTag.MALICIOUS
    assert record.reputation.verdict == "malicious"
    assert "Spamhaus" in record.reputation.blacklists
