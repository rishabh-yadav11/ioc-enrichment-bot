# 🕵️‍♂️ ioc-enrichment-bot
**Production-ready security intelligence at your fingertips.**

[![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)]()
[![Python](https://img.shields.io/badge/python-3.11-blue.svg)]()
[![License](https://img.shields.io/badge/license-MIT-lightgrey.svg)]()

`ioc-enrichment-bot` is a high-performance CLI tool designed for **SOC analysts, Threat Hunters, and Incident Responders**. It transforms raw observables (IPs, Domains, Hashes) into structured, actionable intelligence by aggregating multiple threat intelligence sources into a unified risk profile.

---

## 🚀 Key Features
*   **🔍 Intelligent Detection:** Automated identification of IPv4/v6, FQDNs, and MD5/SHA1/SHA256 hashes.
*   **🛡️ Multi-Source Aggregation:** One-click enrichment across VirusTotal, AbuseIPDB, DNS, ASN, and Geo-intelligence.
*   **⚖️ Confidence Scoring:** A weighted scoring engine that explains *why* a threat is tagged as malicious.
*   **🌐 Dual Architecture (CLI & REST API):** Run via terminal or spin up a high-performance **FastAPI** web service for programmatic integrations.
*   **⚡ High-Speed Caching:** Persistent SQLite cache ensures your API credits are never wasted on repeat lookups.
*   **📂 Enterprise Export:** Clean terminal tables for quick triage, bulk export to JSON/CSV for reporting, or generate **stunning HTML Dashboards** with Tailwind CSS.
*   **🐳 Docker Ready:** Run it anywhere with zero local setup.
*   **🔒 Production Security:**
    *   **API Key Authentication:** Mandatory `X-API-KEY` header for all REST endpoints.
    *   **Stateful Rate Limiting:** Advanced IP/Key-based throttling using D1/SQLite to prevent service abuse.
    *   **CORS Protection:** Configured for secure cross-origin resource sharing.

---

## 🏗 Architecture
The bot follows a clean, modular adapter pattern, exposed through both CLI and FastAPI endpoints:
```text
[Observable] ➔ [Detect/Validate] ➔ [Source Adapters] ➔ [Normalizer] ➔ [Scoring/Tagging] ➔ [CLI / FastAPI / HTML]
                                           ↓
                                     [SQLite Cache]
```

---

## 🛠 Installation

### Option 1: Local Setup (Recommended)
```bash
# Clone and enter
git clone https://github.com/your-repo/ioc-enrichment-bot
cd ioc-enrichment-bot

# Install dependencies
pip install .

# Initialize .env
python -m app.cli config-init
```

### Option 2: Docker
```bash
docker build -t ioc-bot .
docker run --rm -v $(pwd)/.env:/app/.env -p 8000:8000 ioc-bot serve --host 0.0.0.0
```

---

## 📖 Quick Start

### 1. Start the REST API
Expose the core engine as a microservice with built-in Swagger UI:
```bash
python -m app.cli serve
# Open http://localhost:8000/docs in your browser
```

### 2. Single Observable Lookup
```bash
python -m app.cli enrich 8.8.8.8
```

### 3. Bulk File Processing
```bash
python -m app.cli enrich-file --input examples/sample_ips.json --format json
```

### 4. Interactive HTML Export
Generate a beautiful HTML dashboard for management reporting:
```bash
python -m app.cli export --input all --output report.html --format html
```

---

## ⚙️ Configuration
Configure your intelligence feeds in `.env`:
*   `MOCK_MODE`: Set to `False` to use live intelligence.
*   `VIRUSTOTAL_API_KEY`: Your VT v3 API key.
*   `ABUSEIPDB_API_KEY`: Your AbuseIPDB v2 key.

---

## 🧪 Testing
We maintain high code quality with comprehensive unit and integration tests:
```bash
# Run the full test suite
make test
```

---

## 🔮 Roadmap
*   [ ] **Passive DNS Analysis:** Historical record tracking for domains.
*   [ ] **Phishing Screenshotting:** Integrated headless browser for URL analysis.
*   [ ] **EDR Integration:** Automated query of internal endpoint agents.
*   [ ] **Slack/Teams Bot:** Real-time triage in your chat environment.
