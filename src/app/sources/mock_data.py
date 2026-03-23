from typing import Dict, Any, List
from ..models import ObservableType

MOCK_RECORDS: Dict[str, Dict[str, Any]] = {
    "8.8.8.8": {
        "rdap": {
            "org": "Google LLC",
            "abuse_contact": "abuse@google.com",
            "registrar": "ARIN",
            "created_at": "1992-12-01T00:00:00Z"
        },
        "asn": {
            "asn": "AS15169",
            "asn_org": "Google LLC",
            "cidr": "8.8.8.0/24"
        },
        "dns": {
            "reverse_dns": "dns.google",
            "dns_records": ["A", "AAAA"],
            "nameservers": ["ns1.google.com", "ns2.google.com"]
        },
        "geo": {
            "country": "US",
            "region": "California",
            "city": "Mountain View",
            "latitude": 37.4223,
            "longitude": -122.0847
        },
        "reputation": {
            "score": "0/100",
            "verdict": "benign",
            "sources_checked": ["VirusTotal", "AbuseIPDB"],
            "blacklists": [],
            "feed_matches": []
        }
    },
    "google.com": {
        "rdap": {
            "org": "Google LLC",
            "registrar": "MarkMonitor, Inc.",
            "created_at": "1997-09-15T00:00:00Z"
        },
        "dns": {
            "dns_records": ["A", "MX", "NS"],
            "nameservers": ["ns1.google.com", "ns2.google.com"]
        },
        "reputation": {
            "verdict": "benign"
        }
    },
    "bad-domain.xyz": {
        "reputation": {
            "score": "85/100",
            "verdict": "malicious",
            "sources_checked": ["VirusTotal"],
            "blacklists": ["Spamhaus"],
            "feed_matches": ["PhishFeed"]
        }
    },
    "44d88612fea8a8f36de82e1278abb02f": {
        "reputation": {
            "score": "70/75",
            "verdict": "malicious",
            "sources_checked": ["VirusTotal", "MalwareBazaar"],
            "blacklists": ["KnownMalware"],
            "feed_matches": ["EmotetFeed"],
            "stats": {
                "malicious": 65,
                "suspicious": 2,
                "harmless": 0,
                "undetected": 8
            },
            "attribution": {
                "actors": ["WIZARD SPIDER", "TA542"],
                "malware_families": ["Emotet", "TrickBot"],
                "threat_types": ["Botnet", "Ransomware"]
            }
        }
    }
}
