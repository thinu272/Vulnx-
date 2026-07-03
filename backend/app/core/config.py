"""
VulnX Security Platform - core configuration.
All values are overridable via environment variables / .env file.
"""
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "VulnX Security Platform"
    API_V1_STR: str = "/api/v1"
    ENV: str = "development"
    SKIP_DB_INIT: bool = True  # Skip MongoDB init by default in dev mode

    # --- Security ---
    SECRET_KEY: str = "CHANGE_ME_IN_PRODUCTION_32CHARS_MIN"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    # --- MongoDB Atlas ---
    MONGODB_URI: str = "mongodb://mongo:27017"
    MONGODB_DB_NAME: str = "vulnx"

    # --- Redis / Celery ---
    REDIS_URL: str = "redis://redis:6379/0"
    CELERY_BROKER_URL: str = "redis://redis:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/2"

    # --- MinIO object storage ---
    MINIO_ENDPOINT: str = "minio:9000"
    MINIO_ACCESS_KEY: str = "vulnx_admin"
    MINIO_SECRET_KEY: str = "vulnx_secret_key"
    MINIO_SECURE: bool = False
    MINIO_BUCKET_REPORTS: str = "vulnx-reports"
    MINIO_BUCKET_EVIDENCE: str = "vulnx-evidence"

    # --- CORS ---
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    # --- Rate limiting ---
    RATE_LIMIT_DEFAULT: str = "100/minute"

    # --- Scan execution ---
    SCAN_WORKDIR: str = "/data/scan_output"
    SCAN_HARD_TIMEOUT_SECONDS: int = 60 * 60 * 2  # 2h safety cap

    # --- Scanner binaries ---
    NMAP_BIN: str = "nmap"
    NUCLEI_BIN: str = "nuclei"
    SUBFINDER_BIN: str = "subfinder"
    ASSETFINDER_BIN: str = "assetfinder"
    HTTPX_BIN: str = "httpx"
    DNSX_BIN: str = "dnsx"
    NAABU_BIN: str = "naabu"
    SSLYZE_BIN: str = "sslyze"
    WHATWEB_BIN: str = "whatweb"
    NIKTO_BIN: str = "nikto"
    GOBUSTER_BIN: str = "gobuster"
    ZAP_API_URL: str = "http://zap:8080"
    ZAP_API_KEY: str = ""
    OPENVAS_HOST: str = "openvas"
    OPENVAS_PORT: int = 9390
    OPENVAS_USER: str = "admin"
    OPENVAS_PASSWORD: str = "admin"

    # --- Notifications ---
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = "alerts@vulnx.local"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True, extra="ignore")


settings = Settings()
