"""
VulnX unit tests.
Run: cd backend && pytest -v

Uses mongomock-motor for in-memory MongoDB and TestClient for FastAPI routes.
"""
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, patch


# ─── Fixtures ────────────────────────────────────────────────────────────────

@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    """Patch motor to use mongomock so tests never need a real MongoDB."""
    import app.db.mongodb as mongodb_module
    import mongomock_motor
    with patch.object(mongodb_module, "AsyncIOMotorClient") as mock_client:
        mock_client.return_value = mongomock_motor.AsyncMongoMockClient()
        await mongodb_module.init_db()
        yield


@pytest_asyncio.fixture
async def client():
    from app.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


@pytest_asyncio.fixture
async def auth_headers(client):
    """Register a test org+user and return bearer auth headers."""
    resp = await client.post("/api/v1/auth/register", json={
        "org_name": "TestOrg", "full_name": "Test Admin",
        "email": "admin@test.vulnx", "password": "T3stP@ssword!"
    })
    assert resp.status_code == 201
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# ─── Auth tests ───────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_register_creates_user(client):
    resp = await client.post("/api/v1/auth/register", json={
        "org_name": "Acme Corp", "full_name": "Jane Doe",
        "email": "jane@acme.com", "password": "Acme$ecure99"
    })
    assert resp.status_code == 201
    assert "access_token" in resp.json()


@pytest.mark.asyncio
async def test_duplicate_email_rejected(client):
    payload = {"org_name": "Org1", "full_name": "Bob", "email": "bob@org.io", "password": "Pass1234!"}
    await client.post("/api/v1/auth/register", json=payload)
    resp = await client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_login_valid(client):
    await client.post("/api/v1/auth/register", json={
        "org_name": "LoginOrg", "full_name": "Alice", "email": "alice@login.io", "password": "LoginPass1!"
    })
    resp = await client.post("/api/v1/auth/login", json={"email": "alice@login.io", "password": "LoginPass1!"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


@pytest.mark.asyncio
async def test_login_invalid_password(client):
    await client.post("/api/v1/auth/register", json={
        "org_name": "BadPass", "full_name": "Carol", "email": "carol@bad.io", "password": "Good1234!"
    })
    resp = await client.post("/api/v1/auth/login", json={"email": "carol@bad.io", "password": "WRONG"})
    assert resp.status_code == 401


# ─── Asset tests ──────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_create_and_list_asset(client, auth_headers):
    create = await client.post("/api/v1/assets", json={
        "name": "Example Website", "type": "website", "value": "https://example.com", "tags": ["prod"]
    }, headers=auth_headers)
    assert create.status_code == 201
    asset_id = create.json()["id"]

    lst = await client.get("/api/v1/assets", headers=auth_headers)
    assert lst.status_code == 200
    ids = [a["id"] for a in lst.json()]
    assert asset_id in ids


@pytest.mark.asyncio
async def test_get_asset(client, auth_headers):
    create = await client.post("/api/v1/assets", json={
        "name": "Domain Target", "type": "domain", "value": "example.com"
    }, headers=auth_headers)
    asset_id = create.json()["id"]
    resp = await client.get(f"/api/v1/assets/{asset_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["value"] == "example.com"


@pytest.mark.asyncio
async def test_get_asset_not_found(client, auth_headers):
    resp = await client.get("/api/v1/assets/000000000000000000000000", headers=auth_headers)
    assert resp.status_code == 404


# ─── Scan tests ───────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_create_scan(client, auth_headers):
    asset = await client.post("/api/v1/assets", json={
        "name": "Scan Target", "type": "website", "value": "https://target.com"
    }, headers=auth_headers)
    asset_id = asset.json()["id"]

    with patch("app.api.v1.endpoints.scans.orchestrate_scan") as mock_task, \
         patch("app.api.v1.endpoints.scans.notify_scan_started") as mock_notif:
        mock_task.delay = AsyncMock()
        mock_notif.delay = AsyncMock()
        resp = await client.post("/api/v1/scans", json={
            "asset_id": asset_id,
            "scan_type": "port_scan",
            "scanners": ["nmap"],
        }, headers=auth_headers)
    assert resp.status_code == 201
    assert resp.json()["status"] == "queued"


# ─── Dashboard tests ──────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_dashboard_returns_cards(client, auth_headers):
    resp = await client.get("/api/v1/dashboard", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "cards" in data
    assert "charts" in data
    assert "total_assets" in data["cards"]


# ─── Health check ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
