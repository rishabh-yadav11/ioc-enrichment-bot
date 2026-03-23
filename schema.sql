-- Initialize D1 database for ioc-enrichment-bot

CREATE TABLE IF NOT EXISTS cache (
    observable TEXT PRIMARY KEY,
    observable_type TEXT,
    data TEXT,
    fetched_at_utc TIMESTAMP
);

CREATE TABLE IF NOT EXISTS history (
    id TEXT PRIMARY KEY,
    lookup_time_utc TIMESTAMP,
    observable TEXT,
    observable_type TEXT,
    valid BOOLEAN,
    risk_tag TEXT,
    confidence_score REAL,
    summary TEXT,
    full_record TEXT
);

-- Security: API Key management
CREATE TABLE IF NOT EXISTS api_keys (
    key_hash TEXT PRIMARY KEY,
    owner_name TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT 1
);

-- Security: Rate Limiting (IP-based fixed window)
CREATE TABLE IF NOT EXISTS rate_limits (
    identifier TEXT PRIMARY KEY, -- IP or API Key
    request_count INTEGER DEFAULT 0,
    window_start TIMESTAMP
);
