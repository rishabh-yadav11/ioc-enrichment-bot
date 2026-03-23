from .models import EnrichmentRecord, RiskTag, ObservableType

KNOWN_CDN_ASNS = ["AS15169", "AS13335", "AS16509"]  # Google, Cloudflare, Amazon

def apply_tags(record: EnrichmentRecord) -> EnrichmentRecord:
    # 1. CDN
    if record.network.asn in KNOWN_CDN_ASNS:
        record.risk_tag = RiskTag.CDN
        record.tags.append("cdn")

    # 2. Tor Exit (Placeholder for real check)
    if "tor_exit" in record.tags:
        record.risk_tag = RiskTag.TOR_EXIT

    # 3. Malicious based on Reputation
    if record.reputation.verdict == "malicious":
        record.risk_tag = RiskTag.MALICIOUS
    elif record.reputation.verdict == "suspicious":
        record.risk_tag = RiskTag.SUSPICIOUS
    
    # 4. Scanner (Placeholder)
    if "scanner" in record.tags:
        record.risk_tag = RiskTag.SCANNER

    # 5. Benign
    if record.risk_tag == RiskTag.UNKNOWN:
        if record.ownership.org and record.reputation.verdict == "benign":
            record.risk_tag = RiskTag.BENIGN

    return record
