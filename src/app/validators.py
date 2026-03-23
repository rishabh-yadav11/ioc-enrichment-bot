from typing import List, Tuple, Set
from .models import ObservableType
from .detectors import detect_observable_type

def validate_observable(observable: str) -> Tuple[bool, str]:
    if not observable:
        return False, "Empty value"
    
    obs_type = detect_observable_type(observable)
    if obs_type == ObservableType.UNKNOWN:
        return False, f"Could not determine type for: {observable}"
    
    return True, ""

def validate_bulk(observables: List[str]) -> List[Tuple[str, bool, str]]:
    results = []
    seen: Set[str] = set()
    
    for obs in observables:
        obs = obs.strip()
        if not obs:
            continue
            
        if obs in seen:
            results.append((obs, False, "Duplicate value"))
            continue
        
        valid, reason = validate_observable(obs)
        if valid:
            seen.add(obs)
            results.append((obs, True, ""))
        else:
            results.append((obs, False, reason))
            
    return results
