"""
Scan orchestration tasks.

Flow per the architecture diagram:
  user creates scan -> Scan doc (queued) -> orchestrate_scan.delay()
    -> for each scanner: ScanJob doc -> run_single_scanner.delay()
        -> scanner module executes -> findings normalized & stored
        -> Scan.progress_percent updated, severity counters updated
    -> on last scanner: Scan marked completed, notifications fired
"""
import shutil
from datetime import datetime, timedelta
from pathlib import Path

from celery import chord
from croniter import croniter

from app.core.celery_app import celery_app
from app.core.config import settings
from app.models.scan import Scan, ScanJob, ScanStatus, ScheduleFrequency
from app.models.finding import Finding, Severity
from app.models.asset import Asset
from app.scanners.registry import SCANNER_REGISTRY
from app.services.audit import audit_log
from app.tasks.async_utils import run_async


@celery_app.task(name="app.tasks.scan_tasks.orchestrate_scan")
def orchestrate_scan(scan_id: str):
    return run_async(_orchestrate_scan(scan_id))


async def _orchestrate_scan(scan_id: str):
    scan = await Scan.get(scan_id)
    if not scan:
        return
    scan.status = ScanStatus.RUNNING
    scan.started_at = datetime.utcnow()
    await scan.save()

    job_ids = []
    for scanner in scan.scanners:
        job = ScanJob(org_id=scan.org_id, scan_id=str(scan.id), scanner=scanner, status=ScanStatus.QUEUED)
        await job.insert()
        job_ids.append(str(job.id))

    # Try async execution via Celery chord, fall back to sync if Celery unavailable
    try:
        header = [run_single_scanner.s(job_id, scan_id) for job_id in job_ids]
        chord(header)(finalize_scan.s(scan_id))
    except Exception as e:
        # Fallback: run scanners synchronously in dev mode
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"Celery chord failed ({e}), running scanners synchronously")
        for job_id in job_ids:
            await _run_single_scanner(job_id, scan_id, f"sync-{job_id}")
        await _finalize_scan(scan_id)


@celery_app.task(name="app.tasks.scan_tasks.run_single_scanner", bind=True, max_retries=1)
def run_single_scanner(self, job_id: str, scan_id: str):
    return run_async(_run_single_scanner(job_id, scan_id, self.request.id))


async def _run_single_scanner(job_id: str, scan_id: str, celery_task_id: str):
    job = await ScanJob.get(job_id)
    scan = await Scan.get(scan_id)
    asset = await Asset.get(scan.asset_id)
    if not job or not scan or not asset:
        return {"job_id": job_id, "ok": False}

    job.status = ScanStatus.RUNNING
    job.celery_task_id = celery_task_id
    job.started_at = datetime.utcnow()
    await job.save()

    workdir = Path(settings.SCAN_WORKDIR) / scan_id / job.scanner
    workdir.mkdir(parents=True, exist_ok=True)

    runner = SCANNER_REGISTRY.get(job.scanner)
    if runner is None:
        job.status = ScanStatus.FAILED
        job.error_message = f"No runner registered for scanner '{job.scanner}'"
        job.finished_at = datetime.utcnow()
        await job.save()
        return {"job_id": job_id, "ok": False}

    result = await runner(asset.value, scan.options, workdir)

    for f in result.findings:
        finding = Finding(
            org_id=scan.org_id, scan_id=scan_id, asset_id=str(asset.id),
            scanner=f.get("scanner", job.scanner),
            title=f["title"], severity=Severity(f.get("severity", "info")),
            cvss_score=f.get("cvss_score"), cwe=f.get("cwe"), cve=f.get("cve"),
            description=f.get("description", ""), evidence=f.get("evidence", ""),
            recommendation=f.get("recommendation", ""), references=f.get("references", []),
            metadata=f.get("metadata", {}),
        )
        await finding.insert()

    job.status = ScanStatus.COMPLETED if result.success else ScanStatus.FAILED
    job.finished_at = datetime.utcnow()
    job.duration_seconds = result.duration_seconds
    job.findings_count = len(result.findings)
    job.error_message = result.error_message
    await job.save()

    shutil.rmtree(workdir, ignore_errors=True)  # scan artifacts persisted via report objects, not left on disk

    return {"job_id": job_id, "ok": result.success}


@celery_app.task(name="app.tasks.scan_tasks.finalize_scan")
def finalize_scan(results, scan_id: str):
    return run_async(_finalize_scan(scan_id))


async def _finalize_scan(scan_id: str):
    scan = await Scan.get(scan_id)
    if not scan:
        return
    findings = await Finding.find(Finding.scan_id == scan_id).to_list()
    summary = {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0}
    for f in findings:
        summary[f.severity] = summary.get(f.severity, 0) + 1

    asset = await Asset.get(scan.asset_id)
    if asset:
        asset.last_scan_at = datetime.utcnow()
        asset.risk_score = summary["critical"] * 10 + summary["high"] * 7 + summary["medium"] * 4 + summary["low"] * 1.5
        await asset.save()

    scan.status = ScanStatus.COMPLETED
    scan.finished_at = datetime.utcnow()
    scan.progress_percent = 100
    scan.findings_summary = summary
    await scan.save()

    await audit_log(scan.org_id, "scan.completed", "scan", resource_id=scan_id, metadata=summary)

    from app.tasks.notification_tasks import notify_scan_completed
    notify_scan_completed.delay(scan_id)

    if summary["critical"] > 0:
        from app.tasks.notification_tasks import notify_critical_finding
        notify_critical_finding.delay(scan_id, summary["critical"])


@celery_app.task(name="app.tasks.scan_tasks.dispatch_scheduled_scans")
def dispatch_scheduled_scans():
    """Polled every 60s by Celery Beat. Clones scans whose cron schedule is due."""
    return run_async(_dispatch_scheduled_scans())


async def _dispatch_scheduled_scans():
    now = datetime.utcnow()
    recurring = await Scan.find(
        Scan.schedule_frequency != ScheduleFrequency.ONCE,
        Scan.schedule_cron != None,  # noqa: E711
    ).to_list()

    for template in recurring:
        if not template.schedule_cron:
            continue
        itr = croniter(template.schedule_cron, now - timedelta(minutes=1))
        next_run = itr.get_next(datetime)
        if next_run <= now:
            clone = Scan(
                org_id=template.org_id, asset_id=template.asset_id, scan_type=template.scan_type,
                scanners=template.scanners, schedule_frequency=ScheduleFrequency.ONCE,
                options=template.options, created_by=template.created_by,
            )
            await clone.insert()
            orchestrate_scan.delay(str(clone.id))
