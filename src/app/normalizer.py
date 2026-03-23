from typing import List
from .models import EnrichmentRecord, SourceResult, ObservableType, OwnershipModel, NetworkModel, GeoModel, ReputationModel
from datetime import datetime

def normalize_results(observable: str, observable_type: ObservableType, source_results: List[SourceResult]) -> EnrichmentRecord:
    record = EnrichmentRecord(
        observable=observable,
        observable_type=observable_type,
        lookup_time_utc=datetime.utcnow()
    )
    
    record.source_results = source_results
    
    for res in source_results:
        if res.status != "ok":
            continue
            
        data = res.data
        if not data:
            continue
            
        # Map RDAP
        if res.source == "rdap":
            record.ownership.org = data.get("org", record.ownership.org)
            record.ownership.abuse_contact = data.get("abuse_contact", record.ownership.abuse_contact)
            record.ownership.registrar = data.get("registrar", record.ownership.registrar)
            record.ownership.created_at = data.get("created_at", record.ownership.created_at)
            
        # Map ASN
        if res.source == "asn":
            record.network.asn = data.get("asn", record.network.asn)
            record.network.asn_org = data.get("asn_org", record.network.asn_org)
            record.network.cidr = data.get("cidr", record.network.cidr)
            
        # Map DNS
        if res.source == "dns":
            record.network.reverse_dns = data.get("reverse_dns", record.network.reverse_dns)
            record.network.dns_records.extend(data.get("dns_records", []))
            record.network.nameservers.extend(data.get("nameservers", []))
            
        # Map GEO
        if res.source == "geo":
            record.geo.country = data.get("country", record.geo.country)
            record.geo.region = data.get("region", record.geo.region)
            record.geo.city = data.get("city", record.geo.city)
            record.geo.latitude = data.get("latitude", record.geo.latitude)
            record.geo.longitude = data.get("longitude", record.geo.longitude)
            
        # Map Reputation
        if res.source == "reputation":
            record.reputation.score = str(data.get("score", record.reputation.score))
            record.reputation.verdict = data.get("verdict", record.reputation.verdict)
            record.reputation.sources_checked.extend(data.get("sources_checked", []))
            record.reputation.blacklists.extend(data.get("blacklists", []))
            record.reputation.feed_matches.extend(data.get("feed_matches", []))
            
            # Map Stats
            stats = data.get("stats", {})
            if stats:
                record.reputation.stats.malicious += stats.get("malicious", 0)
                record.reputation.stats.suspicious += stats.get("suspicious", 0)
                record.reputation.stats.harmless += stats.get("harmless", 0)
                record.reputation.stats.undetected += stats.get("undetected", 0)

            # Map Attribution
            attr = data.get("attribution", {})
            if attr:
                record.attribution.actors.extend(attr.get("actors", []))
                record.attribution.malware_families.extend(attr.get("malware_families", []))
                record.attribution.threat_types.extend(attr.get("threat_types", []))
            
        # Map Related
        if res.related:
            record.related_indicators.domains.extend(res.related.get("domains", []))
            record.related_indicators.ips.extend(res.related.get("ips", []))
            record.related_indicators.hashes.extend(res.related.get("hashes", []))
            
    # De-duplicate lists
    record.network.dns_records = list(set(record.network.dns_records))
    record.network.nameservers = list(set(record.network.nameservers))
    record.reputation.sources_checked = list(set(record.reputation.sources_checked))
    record.related_indicators.domains = list(set(record.related_indicators.domains))
    record.related_indicators.ips = list(set(record.related_indicators.ips))
    record.related_indicators.hashes = list(set(record.related_indicators.hashes))
    
    return record
