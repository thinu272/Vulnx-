"""
Findings endpoints: list with rich filters, single get, status update,
and dashboard aggregate stats.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from app.core.security import get_current_user, require_role, CurrentUser, UserRole
from app.models.finding import Finding, Severity, FindingStatus
from app.schemas.finding import FindingOut, FindingStatusUpdate
from app.services.audit import audit_log
from datetime import datetime

router = APIRouter()


def _f_out(f: Finding) -> dict:
    return {
        "id": str(f.id), "scan_id": f.scan_id, "asset_id": f.asset_id, "scanner": f.scanner,
        "title": f.title, "severity": f.severity, "cvss_score": f.cvss_score,
        "cwe": f.cwe, "cve": f.cve, "description": f.description, "evidence": f.evidence,
        "recommendation": f.recommendation, "references": f.references,
        "screenshot_url": f.screenshot_url, "status": f.status, "created_at": f.created_at,
    }


@router.get("", response_model=List[FindingOut])
async def list_findings(
    severity: Optional[Severity] = None,
    status: Optional[FindingStatus] = None,
    scanner: Optional[str] = None,
    scan_id: Optional[str] = None,
    asset_id: Optional[str] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1), size: int = Query(25, ge=1, le=200),
    user: CurrentUser = Depends(get_current_user),
):
    q = Finding.find(Finding.org_id == user.org_id)
    if severity:
        q = q.find(Finding.severity == severity)
    if status:
        q = q.find(Finding.status == status)
    if scanner:
        q = q.find(Finding.scanner == scanner)
    if scan_id:
        q = q.find(Finding.scan_id == scan_id)
    if asset_id:
        q = q.find(Finding.asset_id == asset_id)
    findings = await q.sort(-Finding.created_at).skip((page - 1) * size).limit(size).to_list()
    if search:
        lc = search.lower()
        findings = [f for f in findings if lc in f.title.lower() or lc in f.description.lower()]
    return [_f_out(f) for f in findings]


@router.get("/stats")
async def finding_stats(user: CurrentUser = Depends(get_current_user)):
    """Aggregate counts for dashboard cards."""
    base = Finding.find(Finding.org_id == user.org_id)
    result = {}
    for sev in Severity:
        result[sev.value] = await base.find(Finding.severity == sev).count()
    result["total"] = sum(result.values())
    result["open"] = await base.find(Finding.status == FindingStatus.OPEN).count()
    result["fixed"] = await base.find(Finding.status == FindingStatus.FIXED).count()
    return result


@router.get("/{finding_id}", response_model=FindingOut)
async def get_finding(finding_id: str, user: CurrentUser = Depends(get_current_user)):
    f = await Finding.get(finding_id)
    if not f or f.org_id != user.org_id:
        raise HTTPException(404, "Finding not found")
    return _f_out(f)


@router.patch("/{finding_id}/status", response_model=FindingOut)
async def update_finding_status(
    finding_id: str, payload: FindingStatusUpdate,
    user: CurrentUser = Depends(require_role(UserRole.SECURITY_ANALYST)),
):
    f = await Finding.get(finding_id)
    if not f or f.org_id != user.org_id:
        raise HTTPException(404, "Finding not found")
    old_status = f.status
    f.status = payload.status
    f.updated_at = datetime.utcnow()
    await f.save()
    await audit_log(user.org_id, "finding.update_status", "finding", user_id=user.user_id,
                     resource_id=finding_id, metadata={"from": old_status, "to": payload.status})
    return _f_out(f)
