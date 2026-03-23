import asyncio
from typing import List, Optional, Any
from .models import ObservableType, EnrichmentRecord
from .detectors import detect_observable_type
from .sources import RDAPSource, ASNSource, DNSSource, GeoSource, ReputationSource
from .normalizer import normalize_results
from .tagging import apply_tags
from .scoring import calculate_confidence
from .cache import cache as default_cache
from .history import history as default_history

async def enrich_observable_core(
    observable: str, 
    use_cache: bool = True, 
    cache_obj = None, 
    history_obj = None,
    db_session: Any = None
) -> EnrichmentRecord:
    # Use provided objects or defaults
    c = cache_obj or default_cache
    h = history_obj or default_history

    if use_cache:
        cached = await c.get(observable)
        if cached:
            return cached

    obs_type = detect_observable_type(observable)
    
    # Initialize sources (ReputationSource needs session for feed check)
    sources = [
        RDAPSource(),
        ASNSource(),
        DNSSource(),
        GeoSource(),
        ReputationSource(db_session=db_session)
    ]
    
    tasks = []
    for s in sources:
        if s.supports(obs_type):
            tasks.append(s.enrich(observable, obs_type))
            
    results = await asyncio.gather(*tasks)
    
    record = normalize_results(observable, obs_type, results)
    record = apply_tags(record)
    record = calculate_confidence(record)
    
    if record.risk_tag == "benign":
        record.summary = f"Likely safe {obs_type} associated with {record.ownership.org or 'unknown org'}."
    else:
        record.summary = f"{record.risk_tag.capitalize()} {obs_type} with confidence {record.confidence_score:.2f}."

    record = await h.add(record)
    await c.set(record)
    
    return record
