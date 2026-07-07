# VulnX Security Platform

> **Enterprise Vulnerability Management Platform** — Open-source, self-hosted alternative to HostedScan, Qualys VMDR, and Tenable Nessus.

![VulnX Dashboard](docs/dashboard-preview.png)

---

## 🔥 Features

| Category | Capability |
|---|---|
| **Asset Management** | Websites, domains, IPs, CIDRs, cloud assets, API endpoints |
| **13 Scanners** | OWASP ZAP, Nmap, Nuclei, OpenVAS, SSLyze, WhatWeb, Subfinder, Assetfinder, httpx, dnsx, Naabu, Nikto, Gobuster |
| **9 Scan Types** | Passive/Active Web, Network Vuln, SSL, Port, API, Tech Detection, DNS/Subdomain Enum |
| **Findings** | CVSS, CVE, CWE, evidence, screenshot, remediation, status workflow |
| **Reports** | PDF, Excel (7 sheets), CSV, JSON — via MinIO object storage |
| **Real-time** | WebSocket progress tracking per scan job |
| **Scheduling** | One-time, daily, weekly, monthly via Celery Beat |
| **Notifications** | Email, Slack, Discord, Webhook — per-event configurable |
| **RBAC** | Admin › Security Analyst › Auditor › Viewer |
| **Audit Log** | Tamper-evident trail of all security-relevant actions |

---

## 🏗 Architecture

```
Browser (React + TS + Tailwind + MUI)
         │ REST / WebSocket
         ▼
    Nginx (reverse proxy)
         │
    FastAPI Backend ──── MongoDB Atlas (Beanie ODM)
         │
    Redis Queue
         │
    Celery Workers ──── Scanner Engine (13 tools)
         │                    │
    Celery Beat          MinIO (reports, evidence)
    (scheduler)
```

### Module Structure

```
backend/app/
├── api/v1/endpoints/   auth, users, assets, scans, findings, reports, notifications, dashboard, audit
├── core/               config, security (JWT+RBAC), celery_app
├── db/                 MongoDB/Beanie init
├── models/             User, Org, Asset, Scan, ScanJob, Finding, Report, AuditLog
├── scanners/           13 scanner modules + base utilities + registry
├── tasks/              scan_tasks, report_tasks, notification_tasks (Celery)
├── reporting/          excel_report, pdf_report, csv_report, json_report
└── services/           storage (MinIO), audit

frontend/src/
├── api/                axios client + all query functions
├── app/                Router, App root
├── components/         layout (Sidebar, TopBar), dashboard charts, common (StatCard, SeverityBadge…)
├── pages/              Dashboard, Assets, Scans, NewScan, ScanDetail, Findings, Reports, Notifications, Users, Audit, Login
├── store/              Redux: authSlice, themeSlice
└── theme/              MUI dark/light themes
```

---

## 🚀 Quick Start

### Prerequisites
- Docker + Docker Compose v2
- MongoDB Atlas account (free tier works) OR use local Mongo profile

### 1. Clone & configure

```bash
git clone https://github.com/your-org/vulnx.git
cd vulnx
cp .env.example .env
# Edit .env: set SECRET_KEY, MONGODB_URI, MINIO_SECRET_KEY
```

### 2. Generate a secret key

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### 3. Launch the full stack

```bash
docker compose up -d --build
```

This starts MongoDB, Redis, MinIO, the FastAPI backend, Celery worker + beat,
Flower, OWASP ZAP, the React frontend, and an Nginx reverse proxy in front of
everything.

### 4. Atlas production deployment

For production, point at MongoDB Atlas instead of the bundled `mongo`
container: set `MONGODB_URI=mongodb+srv://...` in `.env`, then remove the
`mongo` service block from `docker-compose.yml` (or override it in a
`docker-compose.prod.yml`) before running `docker compose up -d --build`.

Visit **http://localhost** — create your org on first load.

### Monitoring

| Service | URL | Notes |
|---|---|---|
| VulnX UI | http://localhost | Main application |
| API Docs (Swagger) | http://localhost/api/v1/docs | Interactive API |
| Celery Flower | http://localhost:5555 | Worker monitoring |
| MinIO Console | http://localhost:9001 | Object storage |

---

## 📡 API Reference

Full OpenAPI spec at `/api/v1/docs` (Swagger UI) and `/api/v1/redoc`.

### Authentication

```http
POST /api/v1/auth/register
POST /api/v1/auth/login
POST /api/v1/auth/refresh
```

### Core Resources

```http
# Assets
GET    /api/v1/assets
POST   /api/v1/assets
GET    /api/v1/assets/{id}
PUT    /api/v1/assets/{id}
DELETE /api/v1/assets/{id}

# Scans
GET    /api/v1/scans
POST   /api/v1/scans
GET    /api/v1/scans/{id}
POST   /api/v1/scans/{id}/stop
GET    /api/v1/scans/{id}/jobs
WS     /api/v1/scans/{id}/ws?token=<jwt>   ← real-time progress

# Findings
GET    /api/v1/findings                     ← rich filters: severity, status, scanner, search
GET    /api/v1/findings/stats
GET    /api/v1/findings/{id}
PATCH  /api/v1/findings/{id}/status

# Reports
POST   /api/v1/reports/generate             ← queues async generation
GET    /api/v1/reports
GET    /api/v1/reports/{id}/download
GET    /api/v1/reports/{id}/url             ← presigned MinIO URL

# Dashboard
GET    /api/v1/dashboard                    ← all cards + chart series in one call

# Users
GET    /api/v1/users/me
GET    /api/v1/users
POST   /api/v1/users/invite
PATCH  /api/v1/users/{id}/role
DELETE /api/v1/users/{id}

# Notifications
GET    /api/v1/notifications
POST   /api/v1/notifications
POST   /api/v1/notifications/test
DELETE /api/v1/notifications/{id}

# Audit
GET    /api/v1/audit
```

---

## 🔒 Security Implementation

| Control | Implementation |
|---|---|
| Authentication | JWT access (30m) + refresh (7d) tokens, bcrypt password hashing |
| RBAC | 4-tier role hierarchy enforced via FastAPI dependency injection |
| Rate Limiting | `slowapi` per-IP limits (100 req/min default, 10/min on register) |
| Input Validation | Pydantic v2 strict validation on all request models |
| Scanner Isolation | No `shell=True`, hard timeouts, workdirs wiped post-scan |
| Security Headers | X-Content-Type-Options, X-Frame-Options, CSP, Referrer-Policy |
| Audit Logging | All auth events, mutations, scan lifecycle → MongoDB `audit_logs` |
| Object Storage | Reports/evidence in MinIO (presigned URL access, not public) |
| CORS | Allowlist-only, configurable via env |

---

## 🔧 Adding a Scanner

1. Create `backend/app/scanners/my_scanner.py` with:
   ```python
   async def run(target: str, options: dict, workdir: Path) -> ScanResult:
       # run subprocess or API call
       # return ScanResult with normalized findings[]
   ```
2. Add the name to `ScannerName` enum in `models/scan.py`
3. Register in `scanners/registry.py`
4. Optionally add to `ScanType.default_scanners` in the model

---

## 🧪 Running Tests

```bash
cd backend
pip install -r requirements.txt
pytest tests/ -v
```

---

## 📊 MongoDB Collections

| Collection | Description |
|---|---|
| `organizations` | Tenant orgs (slug, plan, active) |
| `users` | Auth, RBAC role, org membership |
| `assets` | Scan targets with risk score tracking |
| `scans` | Scan runs: type, scanners, status, findings summary |
| `scan_jobs` | Per-scanner Celery task with status, duration, findings count |
| `scan_profiles` | Reusable named scan configurations |
| `findings` | Normalized vulnerabilities: CVSS, CVE, CWE, evidence, status |
| `reports` | Generated report metadata + MinIO object key |
| `notification_channels` | Alert channel config per org |
| `audit_logs` | Tamper-evident action trail |

---

## ⚠️ Known Limitations

- **OpenVAS/Greenbone** requires a running GVM instance and the optional
  `python-gvm` dependency (commented out in `requirements.txt`). The scanner
  module defines the full contract and polling flow; uncomment the dependency
  and set `OPENVAS_*` env vars to go live against your GVM deployment.
- **OWASP ZAP** connects to the `zap` container's REST API in daemon mode.
  For authenticated scans, extend `zap_scanner.py` to set up ZAP's HTML-form
  or script-based authentication before the active scan.
- **Screenshot capture** (`Finding.screenshot_url`) is modeled but not yet
  wired to a headless-browser capture step — add one (e.g. Playwright) in
  the scanner layer if visual evidence is required.
- Scanner binaries (`nmap`, `nuclei`, `subfinder`, etc.) must be present in
  the backend/worker image `PATH`; see `backend/Dockerfile` for the install
  steps. Some ProjectDiscovery tools are Go binaries built at image-build
  time, which adds to initial build duration.
- Wordlists for Gobuster (`/usr/share/wordlists/dirb/common.txt`) are not
  bundled in the base image; mount or install a wordlist package in your
  deployment.

## 🏷 License

MIT — see [LICENSE](LICENSE) for details.
#   j u s t  
 #   S u b _ D o m a i n _ F i n d e r  
 