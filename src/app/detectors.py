import re
import ipaddress
from typing import Optional
from .models import ObservableType

def detect_observable_type(observable: str) -> ObservableType:
    observable = observable.strip()
    
    # Check for IP (IPv4 and IPv6)
    try:
        ipaddress.ip_address(observable)
        return ObservableType.IP
    except ValueError:
        pass

    # Check for Hash
    if re.match(r"^[a-fA-F0-9]{32}$", observable):
        return ObservableType.HASH  # MD5
    if re.match(r"^[a-fA-F0-9]{40}$", observable):
        return ObservableType.HASH  # SHA1
    if re.match(r"^[a-fA-F0-9]{64}$", observable):
        return ObservableType.HASH  # SHA256

    # Check for Domain
    # Very basic FQDN regex
    domain_regex = r"^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,6}$"
    if re.match(domain_regex, observable):
        return ObservableType.DOMAIN

    # Check for URL
    if observable.startswith(("http://", "https://")):
        return ObservableType.URL

    return ObservableType.UNKNOWN
