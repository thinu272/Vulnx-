# VulnX Platform Documentation

---

## Table of Contents
1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Setup & Installation](#setup--installation)
   - [Clone Repository](#clone-repository)
   - [Environment Configuration](#environment-configuration)
   - [Generate Secret Key](#generate-secret-key)
   - [Docker Compose](#docker-compose)
4. [Running the Backend](#running-the-backend)
5. [Running the Frontend](#running-the-frontend)
6. [API Reference](#api-reference)
   - [Authentication](#authentication)
   - [Assets](#assets)
   - [Scans](#scans)
7. [Authentication Flow](#authentication-flow)
8. [Scan Lifecycle](#scan-lifecycle)
9. [Troubleshooting Guide](#troubleshooting-guide)
   - [Common Errors](#common-errors)
   - [Debugging Steps](#debugging-steps)
10. [Production Deployment](#production-deployment)
11. [FAQ](#faq)
12. [Contributing](#contributing)
---

## Overview
VulnX is an open‑source vulnerability assessment platform that combines a **FastAPI** backend, a **React/Vite** frontend, and a suite of security scanners (Nmap, OWASP ZAP, Nuclei, etc.) orchestrated via **Celery**. The platform provides a UI for asset management, scan configuration, real‑time monitoring, and results export.

---

## Prerequisites
- **Docker Desktop** with **Docker Compose v2**
- **Python 3.11+** (for backend tooling and tests)
- **Node.js 20+** and **npm** (frontend development)
- (Optional) **MongoDB Atlas** account for production‑grade persistence
- **Redis** (used by Celery) – started automatically by Docker Compose
- **MinIO** (object storage for scan artefacts) – started automatically by Docker Compose

---

## Setup & Installation
### Clone Repository
```bash
git clone https://github.com/your-org/vulnx.git
cd vulnx
```

### Environment Configuration
1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```
2. Open `.env` and set the following variables:
   - `SECRET_KEY` – a random 64‑character hex string (see step below)
   - `MONGODB_URI` – MongoDB connection string (e.g., `mongodb://mongo:27017/vulnx` for local dev or your Atlas URI for production)
   - `MINIO_SECRET_KEY` – secret for MinIO access (any strong password)
   - Adjust any other service‑specific variables if needed (Redis, Celery broker, etc.)

### Generate Secret Key
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```
Copy the output and paste it into the `SECRET_KEY` field in `.env`.

### Docker Compose
Start the entire stack (MongoDB, Redis, MinIO, FastAPI, Celery, Flower, OWASP ZAP, React UI, Nginx proxy):
```bash
docker compose up -d --build
```
The command will pull/build all images and run them in detached mode.

---

## Running the Backend
You can run the backend API independently for testing or development:
```bash
cd backend
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
# Optional: run the test suite
python -m pytest tests/ -v
# Start the development server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
The API will be reachable at `http://localhost:8000`. Swagger UI is available at `http://localhost/api/v1/docs` (proxied through Nginx when the full stack is up).

---

## Running the Frontend
```bash
cd frontend
npm install
npm run dev   # Vite dev server, typically http://localhost:5173
```
When the full Docker stack is running, the UI is exposed at `http://localhost` via Nginx.

---

## API Reference
All endpoints are versioned under `/api/v1/`.

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| **POST** | `/auth/register` | Register a new user. Returns JWT on success. |
| **POST** | `/auth/login` | Authenticate and receive JWT. |
| **GET** | `/auth/me` | Retrieve current user information (requires JWT). |

### Assets
| Method | Endpoint | Description |
|--------|----------|-------------|
| **GET** | `/assets` | List assets (targets) the current org can scan. |
| **POST** | `/assets` | Create a new asset (e.g., hostname/IP). |
| **DELETE** | `/assets/{id}` | Remove an asset. |

### Scans
| Method | Endpoint | Description |
|--------|----------|-------------|
| **POST** | `/scans` | Create a scan. Body includes `target_ids`, `scan_type`, and optional `schedule`. |
| **GET** | `/scans` | List scans for the current org. |
| **GET** | `/scans/{id}` | Get details and current status of a specific scan. |
| **POST** | `/scans/{id}/restart` | Restart a failed or completed scan. |
| **DELETE** | `/scans/{id}` | Cancel a pending/running scan. |

---

## Authentication Flow
1. **Registration** – User provides email, password, and optional organization name.
2. **Login** – Credentials are validated; a JWT containing `user_id`, `org_id`, and `role` is issued.
3. **Authorization** – The JWT is sent in the `Authorization: Bearer <token>` header for protected endpoints. The backend validates the token and enforces role‑based access via `core/security.py`.

---

## Scan Lifecycle
1. **Create Scan** – POST `/scans` creates a `Scan` document and enqueues a Celery task `orchestrate_scan`.
2. **Orchestration** – The task selects enabled scanner containers (e.g., `nmap`, `zap`, `nuclei`) and launches them.
3. **Scanner Execution** – Each scanner runs inside its own Docker container, writes findings to MinIO, and stores metadata in MongoDB.
4. **Progress Updates** – Scan status (`Pending`, `Running`, `Completed`, `Failed`) is persisted and pushed to the UI via WebSocket.
5. **Result Export** – Findings can be downloaded as JSON, CSV, or PDF from the scan detail page.

---

## Troubleshooting Guide
### Common Errors
- **`ERR_CONNECTION_REFUSED` on `/api/v1/scans`** – Backend API is not reachable. Verify Docker containers are up (`docker compose ps`) and that the Nginx proxy points to the correct backend port.
- **`401 Unauthorized` after signup/login** – The frontend interceptor was redirecting auth routes. This has been fixed; ensure you have the latest `client.ts` changes.
- **MongoDB connection failures (`[Errno 11001] getaddrinfo failed`)** – The `MONGODB_URI` in `.env` is incorrect or the MongoDB container is not running. Check container logs.
- **Celery worker not processing scans** – Verify the `worker` service is healthy (`docker compose logs worker`). Ensure Redis is reachable (`REDIS_URL` env var).

### Debugging Steps
1. **Check Docker Compose status**:
   ```bash
   docker compose ps
   ```
2. **Inspect logs** for a specific service, e.g.,
   ```bash
   docker compose logs backend
   docker compose logs worker
   ```
3. **Validate environment variables** – `cat .env` and ensure all secrets are set.
4. **Test API directly** (bypass the UI):
   ```bash
   curl -X POST http://localhost/api/v1/auth/register -H "Content-Type: application/json" -d '{"email":"test@example.com","password":"Secret123"}'
   ```
5. **Inspect MongoDB** – Connect with a Mongo client (`mongosh`) using the URI from `.env` and verify the `vulnx` database and collections exist.

---

## Production Deployment
1. **Replace local MongoDB** – Set `MONGODB_URI` to your Atlas connection string.
2. **Scale services** – Adjust Docker resources (CPU/memory) in Docker Desktop or your orchestration platform.
3. **Secure secrets** – Use a secret manager or Docker secrets for `SECRET_KEY`, `MINIO_SECRET_KEY`, and any scanner API keys.
4. **HTTPS** – Terminate TLS at Nginx or a cloud load balancer. Provide valid certificates via environment variables (`NGINX_SSL_CERT`, `NGINX_SSL_KEY`).
5. **Monitoring** – Enable Prometheus metrics in the backend (`PROMETHEUS_ENABLE=true`) and view them via Grafana.

---

## FAQ
**Q:** *Can I run the frontend without Docker?*  
**A:** Yes. After installing Node.js, run `npm install && npm run dev` inside `frontend`. Ensure the backend API URL (`VITE_API_URL`) points to the running FastAPI instance.

**Q:** *Where are scan artefacts stored?*  
**A:** Scan artefacts (raw output, screenshots) are uploaded to MinIO and referenced in the MongoDB `Finding` documents.

**Q:** *How do I add a new scanner?*  
**A:** Create a Docker image for the scanner, add a service definition in `docker-compose.yml`, and extend `backend/app/services/scanners.py` with the orchestration logic.

---

## Contributing
We welcome contributions! Please follow these steps:
1. Fork the repository.
2. Create a feature branch.
3. Write tests for your changes.
4. Ensure `python -m pytest` passes.
5. Submit a pull request with a clear description.

---

*Happy hacking!*
