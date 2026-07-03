# VulnX Setup Guide

## Quick Start

### Prerequisites
- Docker + Docker Compose v2
- MongoDB Atlas account (free tier works) OR local MongoDB profile
- Python 3.11+ for backend test setup

### 1. Clone & configure

```bash
git clone https://github.com/your-org/vulnx.git
cd vulnx
cp .env.example .env
# Edit .env: set SECRET_KEY, MONGODB_URI, MINIO_SECRET_KEY
```

### 2. Generate a secret key

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 3. Launch the full stack

```bash
docker compose up -d --build
```

This starts MongoDB, Redis, MinIO, the FastAPI backend, Celery worker + beat, Flower, OWASP ZAP, the React frontend, and an Nginx reverse proxy.

### 4. Run backend tests

```bash
cd backend
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pytest tests/ -v
```

### 5. Access the app

- VulnX UI: `http://localhost`
- API Docs (Swagger): `http://localhost/api/v1/docs`
- Celery Flower: `http://localhost:5555`
- MinIO Console: `http://localhost:9001`

## Production Notes

For a production deployment, point at MongoDB Atlas instead of the bundled `mongo` container:

- Set `MONGODB_URI=mongodb+srv://...` in `.env`
- Remove or override the `mongo` service block in `docker-compose.yml`
- Run `docker compose up -d --build`

## Notes

- Use the same Python environment for backend setup and tests.
- If you already have a project-level wrapper, run commands from `vulnx/backend`.
- The repository also includes a frontend app in `vulnx/frontend` and a reverse-proxy configuration in `vulnx/docker/nginx`.

## Quick Start Guide for VulnX Security Platform

### Overview
This guide walks you through setting up the **VulnX** platform from scratch, covering both the backend and frontend components. Follow each step to get a fully functional local development environment.

---

#### Prerequisites
- **Docker** (Docker Desktop) with **Docker Compose v2**
- **Python 3.11+** (for backend tooling)
- **Node.js 20+** and **npm** (for the frontend)
- (Optional) **MongoDB Atlas** account for production‑grade database

---

#### 1. Clone the Repository
```bash
git clone https://github.com/your-org/vulnx.git
cd vulnx
cp .env.example .env
```
Edit `.env` and set `SECRET_KEY`, `MONGODB_URI`, `MINIO_SECRET_KEY`.

---

#### 2. Generate a Secret Key
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```
Copy output into `SECRET_KEY`.



#### 3. Backend Setup
```bash
cd backend
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pytest tests/ -v   # optional test run
# Run backend API locally (development server)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
All tests should pass.



#### 4. Launch the Full Stack
```bash
docker compose up -d --build
```
Services started: MongoDB, Redis, MinIO, FastAPI, Celery, Flower, OWASP ZAP, React, Nginx.



#### 5. Frontend Development
```bash
cd frontend
npm install
npm run dev   # starts Vite dev server at http://localhost:5173
```
> Note: `npm start` script is not defined; use `npm run dev`.



#### 6. Access the App
- UI: `http://localhost`
- API Docs: `http://localhost/api/v1/docs`
- Flower: `http://localhost:5555`
- MinIO Console: `http://localhost:9001`

---
#### 8. Scans

- **Start a scan**: Use the UI “Create Scan” button or call the API `POST /api/v1/scans` with target assets.
- **Monitor progress**: The “Scans” page shows live status (`Pending`, `Running`, `Completed`, `Failed`). Real‑time updates are pushed via WebSocket.
- **Inspect results**: Once completed, view findings under the scan details or export via the “Export” button (PDF/CSV/JSON).
- **Troubleshooting incomplete scans**:
  - Verify required scanner containers are running (`docker compose ps`). Typical containers: `zap`, `nmap`, `nuclei`.
  - Check Celery worker logs: `docker compose logs worker`.
  - Ensure the backend API is reachable and the database connection is healthy.
  - Restart a failed scan from the UI or via `POST /api/v1/scans/{id}/restart`.
- **Common issues**:
  - Missing API keys or credentials for external scanners.
  - Network timeouts or blocked ports.
  - Insufficient Docker resources (CPU/memory). Increase limits in Docker Desktop settings.

---

#### 7. Production Tips
- Set `MONGODB_URI` to your Atlas URI.
- Remove/override the local `mongo` service in `docker-compose.yml`.
- Re‑run `docker compose up -d --build`.

---

#### 8. Troubleshooting
- Frontend fails: ensure you run `npm run dev`.
- Docker containers exit: check logs via `docker compose logs <service>`.
- Tests fail: verify same Python env used for install and test.

---

*Happy hacking!*
