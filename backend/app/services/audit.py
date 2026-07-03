"""
Centralized audit logging. Every sensitive mutating action in the platform
(auth, scan lifecycle, finding status changes, report generation, user/role
changes) should call audit_log() so we have a tamper-evident trail.
"""
from typing import Optional

from app.models.report import AuditLog


async def audit_log(
    org_id: str,
    action: str,
    resource_type: str,
    user_id: Optional[str] = None,
    resource_id: Optional[str] = None,
    ip_address: Optional[str] = None,
    metadata: Optional[dict] = None,
) -> None:
    await AuditLog(
        org_id=org_id,
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        ip_address=ip_address,
        metadata=metadata or {},
    ).insert()
