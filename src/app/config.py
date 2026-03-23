import os
from pathlib import Path

# A lightweight config loader that doesn't depend on pydantic-settings
# for Cloudflare Worker compatibility.

class Settings:
    def __init__(self):
        self.MOCK_MODE = self._get_bool("MOCK_MODE", True)
        self.DATA_DIR = Path(os.getenv("DATA_DIR", "./data"))
        self.TTL_HOURS = int(os.getenv("TTL_HOURS", "24"))
        self.LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

        self.VIRUSTOTAL_API_KEY = os.getenv("VIRUSTOTAL_API_KEY", "")
        self.ABUSEIPDB_API_KEY = os.getenv("ABUSEIPDB_API_KEY", "")
        self.IPGEOLOCATION_API_KEY = os.getenv("IPGEOLOCATION_API_KEY", "")
        self.WHOIS_API_KEY = os.getenv("WHOIS_API_KEY", "")
        self.ASN_LOOKUP_API_KEY = os.getenv("ASN_LOOKUP_API_KEY", "")

        self.ENABLE_URL_ENRICHMENT = self._get_bool("ENABLE_URL_ENRICHMENT", False)
        self.MASTER_API_KEY = os.getenv("MASTER_API_KEY", "ioc-bot-dev-key")

        # Create data dir if local
        if not str(self.DATA_DIR).startswith("/app") and not self.DATA_DIR.exists():
            try:
                self.DATA_DIR.mkdir(parents=True, exist_ok=True)
            except Exception:
                pass

    def _get_bool(self, key: str, default: bool) -> bool:
        val = os.getenv(key)
        if val is None:
            return default
        return val.lower() in ("true", "1", "yes")

settings = Settings()
