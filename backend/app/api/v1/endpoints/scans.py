"""
Scan management endpoints: create, list, get, stop + WebSocket progress tracking.
"""
import asyncio
import logging
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect
from app.core.security import get_current_user, require_role, CurrentUser, UserRole
from app.models.scan import Scan, ScanJob, ScanStatus, ScheduleFrequency
from app.models.asset import Asset
from app.schemas.scan import ScanCreate, ScanOut
from app.services.audit import audit_log
from app.tasks.scan_tasks import orchestrate_scan
from app.tasks.notification_tasks import notify_scan_started
from croniter import croniter

from dashboard.logging_helper import get_logger, log_event
logger = get_logger(__name__)

router = APIRouter()

_FREQUENCY_CRON = {
    ScheduleFrequency.DAILY: "0 0 * * *",
    ScheduleFrequency.WEEKLY: "0 0 * * 1",
    ScheduleFrequency.MONTHLY: "0 0 1 * *",
}


def _scan_out(s: Scan) -> dict:
    return {
        "id": str(s.id), "asset_id": s.asset_id, "scan_type": s.scan_type,
        "scanners": list(s.scanners), "status": s.status,
        "progress_percent": s.progress_percent, "findings_summary": s.findings_summary,
        "started_at": s.started_at, "finished_at": s.finished_at, "created_at": s.created_at,
    }


@router.get("", response_model=List[ScanOut])
async def list_scans(
    status: Optional[str] = None,
    asset_id: Optional[str] = None,
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
    user: CurrentUser = Depends(get_current_user),
):
    q = Scan.find(Scan.org_id == user.org_id)
    if status:
        q = q.find(Scan.status == status)
    if asset_id:
        q = q.find(Scan.asset_id == asset_id)
    scans = await q.sort(-Scan.created_at).skip((page - 1) * size).limit(size).to_list()
    return [_scan_out(s) for s in scans]


@router.post("", status_code=201, response_model=ScanOut)
async def create_scan(
    payload: ScanCreate,
    user: CurrentUser = Depends(require_role(UserRole.SECURITY_ANALYST)),
):
    # Convert string inputs to enums if necessary
    if isinstance(payload.scan_type, str):
        from app.models.scan import ScanType
        payload.scan_type = ScanType(payload.scan_type)
    if isinstance(payload.schedule_frequency, str):
        from app.models.scan import ScheduleFrequency
        payload.schedule_frequency = ScheduleFrequency(payload.schedule_frequency.lower())

    asset = await Asset.get(payload.asset_id)
    if not asset or asset.org_id != user.org_id:
        raise HTTPException(404, "Asset not found")

    scanners = payload.scanners or payload.scan_type.default_scanners
    if not scanners:
        raise HTTPException(400, "No scanners selected and no default for this scan type")

    cron = None
    if payload.schedule_frequency != ScheduleFrequency.ONCE:
        cron = payload.schedule_cron or _FREQUENCY_CRON[payload.schedule_frequency]
        if not croniter.is_valid(cron):
            raise HTTPException(400, f"Invalid cron expression: {cron}")

    scan = Scan(
        org_id=user.org_id, asset_id=payload.asset_id, scan_type=payload.scan_type,
        scanners=scanners, options=payload.options,
        schedule_frequency=payload.schedule_frequency, schedule_cron=cron,
        created_by=user.user_id,
    )
    await scan.insert()
    await audit_log(user.org_id, "scan.create", "scan", user_id=user.user_id, resource_id=str(scan.id))
    
    # Try to execute scan asynchronously via Celery, or fall back to synchronous execution in dev mode
    try:
        orchestrate_scan.delay(str(scan.id))
        try:
            notify_scan_started.delay(str(scan.id))
        except Exception as ne:
            logger.warning(f"Failed to queue notification: {ne}")
    except Exception as e:
        logger.warning(f"Celery task failed ({e}), running scan synchronously in dev mode")
        # Run orchestration synchronously in background task
        asyncio.create_task(_run_scan_sync(str(scan.id)))

    
    return _scan_out(scan)


async def _run_scan_sync(scan_id: str):
    """Run scan orchestration synchronously in dev mode when Celery is unavailable."""
    try:
        from app.tasks.scan_tasks import _orchestrate_scan
        await _orchestrate_scan(scan_id)
        logger.info(f"[DEV MODE] Scan {scan_id} completed synchronously")
    except Exception as e:
        logger.error(f"[DEV MODE] Scan {scan_id} failed: {e}", exc_info=True)


@router.get("/{scan_id}", response_model=ScanOut)
async def get_scan(scan_id: str, user: CurrentUser = Depends(get_current_user)):
    scan = await Scan.get(scan_id)
    if not scan or scan.org_id != user.org_id:
        raise HTTPException(404, "Scan not found")
    return _scan_out(scan)


@router.post("/{scan_id}/stop", response_model=ScanOut)
async def stop_scan(
    scan_id: str,
    user: CurrentUser = Depends(require_role(UserRole.SECURITY_ANALYST)),
):
    scan = await Scan.get(scan_id)
    if not scan or scan.org_id != user.org_id:
        raise HTTPException(404, "Scan not found")
    if scan.status not in (ScanStatus.QUEUED, ScanStatus.RUNNING):
        raise HTTPException(400, "Scan is not active")

    # Revoke pending Celery tasks for all queued jobs
    from app.core.celery_app import celery_app as capp
    jobs = await ScanJob.find(ScanJob.scan_id == scan_id).to_list()
    for job in jobs:
        if job.celery_task_id:
            capp.control.revoke(job.celery_task_id, terminate=True)
        job.status = ScanStatus.STOPPED
        await job.save()

    scan.status = ScanStatus.STOPPED
    scan.finished_at = datetime.utcnow()
    await scan.save()
    await audit_log(user.org_id, "scan.stop", "scan", user_id=user.user_id, resource_id=scan_id)
    return _scan_out(scan)


@router.get("/{scan_id}/jobs")
async def get_scan_jobs(scan_id: str, user: CurrentUser = Depends(get_current_user)):
    scan = await Scan.get(scan_id)
    if not scan or scan.org_id != user.org_id:
        raise HTTPException(404, "Scan not found")
    jobs = await ScanJob.find(ScanJob.scan_id == scan_id).to_list()
    return [
        {
            "id": str(j.id), "scanner": j.scanner, "status": j.status,
            "started_at": j.started_at, "finished_at": j.finished_at,
            "duration_seconds": j.duration_seconds, "findings_count": j.findings_count,
            "error_message": j.error_message, "log_lines": j.log_lines[-50:],
        }
        for j in jobs
    ]


# ─── WebSocket: real-time scan progress ─────────────────────────────────────
import asyncio, json as _json
from jose import jwt, JWTError
from app.core.config import settings as cfg


@router.websocket("/{scan_id}/ws")
async def scan_progress_ws(scan_id: str, websocket: WebSocket, token: str = ""):
    """
    WS URL: ws://host/api/v1/scans/{scan_id}/ws?token=<access_jwt>
    Sends a JSON progress update every 3 seconds until the scan ends.
    """
    await websocket.accept()
    try:
        payload = jwt.decode(token, cfg.SECRET_KEY, algorithms=[cfg.ALGORITHM])
        if payload.get("type") != "access":
            await websocket.close(code=4001)
            return
    except JWTError:
        await websocket.close(code=4001)
        return

    try:
        while True:
            scan = await Scan.get(scan_id)
            if not scan:
                await websocket.send_text(_json.dumps({"error": "not_found"}))
                break
            jobs = await ScanJob.find(ScanJob.scan_id == scan_id).to_list()
            completed = sum(1 for j in jobs if j.status in (ScanStatus.COMPLETED, ScanStatus.FAILED, ScanStatus.STOPPED))
            total = len(jobs) or 1
            progress = int((completed / total) * 100)

            await websocket.send_text(_json.dumps({
                "scan_id": scan_id,
                "status": scan.status,
                "progress_percent": progress,
                "jobs": [{"scanner": j.scanner, "status": j.status, "findings_count": j.findings_count} for j in jobs],
                "findings_summary": scan.findings_summary,
            }))

            if scan.status in (ScanStatus.COMPLETED, ScanStatus.FAILED, ScanStatus.STOPPED):
                break
            await asyncio.sleep(3)
    except WebSocketDisconnect:
        pass
    finally:
        await websocket.close()
