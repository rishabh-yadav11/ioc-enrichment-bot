from .models import EnrichmentRecord, SourceResult, ObservableType, RiskRule

def calculate_confidence(record: EnrichmentRecord) -> EnrichmentRecord:
    # 1. Standard Confidence Logic (Existing)
    successful_sources = [s for s in record.source_results if s.status == "ok"]
    if not record.source_results:
        record.confidence_score = 0.0
        record.confidence_reason = "No sources checked."
        return record
        
    weight_sum = sum(s.quality_weight for s in successful_sources)
    score_float = weight_sum / sum(s.quality_weight for s in record.source_results)
    reasons = [f"{len(successful_sources)} sources provided data."]
    
    if len(successful_sources) == 1: 
        score_float *= 0.8
        reasons.append("Low diversity of data sources.")
        
    record.confidence_score = min(max(score_float, 0.0), 1.0)
    record.confidence_reason = " ".join(reasons)

    # 2. Industry-Aligned Risk Scoring (0-100)
    # Modeled after Recorded Future / Mandiant
    risk_score = 0
    rules = []

    # Rule: Match in Threat Feeds
    if record.reputation.feed_matches:
        count = len(record.reputation.feed_matches)
        inc = min(count * 25, 70)
        risk_score += inc
        rules.append(RiskRule(
            rule="Known Malicious Infrastructure",
            criticality=3 if count == 1 else 4,
            evidence=f"Observable matched in {count} active threat intelligence feeds."
        ))

    # Rule: Dangerous Geo/ASN (Simplified example)
    HIGH_RISK_ASNS = ["AS4134", "AS4837"] # Sample high-risk ASNs
    if record.network.asn in HIGH_RISK_ASNS:
        risk_score += 15
        rules.append(RiskRule(
            rule="High-Risk Network Hosting",
            criticality=2,
            evidence=f"Hosted on ASN {record.network.asn}, historically linked to brute-force activity."
        ))

    # Rule: Suspicious/Malicious Verdicts
    if record.reputation.verdict == "malicious":
        risk_score += 20
    elif record.reputation.verdict == "suspicious":
        risk_score += 10

    # Finalize Risk Model
    record.risk.score = min(risk_score, 100)
    if record.risk.score >= 70: record.risk.criticality = "very high"
    elif record.risk.score >= 40: record.risk.criticality = "high"
    elif record.risk.score >= 20: record.risk.criticality = "medium"
    else: record.risk.criticality = "low"
    
    record.risk.rules_triggered = rules

    return record
