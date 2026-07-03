"""
VulnX Security Platform — FastAPI application entry-point.

Security headers, CORS, rate-limiting, lifespan DB init and full API router
are wired here. The /api/v1/docs (Swagger) and /api/v1/redoc endpoints are
available for interactive API exploration.
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.core.config import settings
from app.db.mongodb import init_db
from app.api.v1.router import api_router
from app.services.storage import ensure_buckets

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("[START] Application startup...")
    if not settings.SKIP_DB_INIT:
        logger.info("Initializing database...")
        await init_db()
        logger.info("[OK] Database initialized")
    else:
        logger.info("[SKIP] Skipping database initialization (SKIP_DB_INIT=true)")
    
    try:
        logger.info("Checking MinIO buckets...")
        ensure_buckets()
        logger.info("[OK] MinIO buckets ready")
    except Exception as e:
        logger.warning(f"[WARN] MinIO not available: {e}")
    
    logger.info("[OK] Application startup complete")
    yield
    logger.info("[STOP] Application shutdown")


limiter = Limiter(key_func=get_remote_address, default_limits=[settings.RATE_LIMIT_DEFAULT])

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Enterprise Vulnerability Management Platform API",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=()"
    return response


app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/health", include_in_schema=False)
async def health():
    return {"status": "ok", "product": settings.PROJECT_NAME}
