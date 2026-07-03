"""Audit log read endpoint (admin/auditor only)."""
from fastapi import APIRouter, Depends, Query
from app.core.security import require_role, CurrentUser, UserRole
from app.models.report import AuditLog

router = APIRouter()

@router.get("")
async def list_audit_logs(
    page: int = Query(1, ge=1), size: int = Query(50, ge=1, le=200),
    user: CurrentUser = Depends(require_role(UserRole.AUDITOR)),
):
    logs = await AuditLog.find(AuditLog.org_id == user.org_id).sort(-AuditLog.created_at).skip((page-1)*size).limit(size).to_list()
    return [{"id": str(l.id), "action": l.action, "resource_type": l.resource_type,
             "resource_id": l.resource_id, "user_id": l.user_id,
             "ip_address": l.ip_address, "metadata": l.metadata, "created_at": l.created_at} for l in logs]
