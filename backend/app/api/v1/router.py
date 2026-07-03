from fastapi import APIRouter
from app.api.v1.endpoints import auth, assets, scans, findings, reports, notifications, users, dashboard, audit

api_router = APIRouter()
api_router.include_router(auth.router,          prefix="/auth",          tags=["Authentication"])
api_router.include_router(users.router,         prefix="/users",         tags=["Users"])
api_router.include_router(assets.router,        prefix="/assets",        tags=["Assets"])
api_router.include_router(scans.router,         prefix="/scans",         tags=["Scans"])
api_router.include_router(findings.router,      prefix="/findings",      tags=["Findings"])
api_router.include_router(reports.router,       prefix="/reports",       tags=["Reports"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
api_router.include_router(dashboard.router,     prefix="/dashboard",     tags=["Dashboard"])
api_router.include_router(audit.router,         prefix="/audit",         tags=["Audit"])
