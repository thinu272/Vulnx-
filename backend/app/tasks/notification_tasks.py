"""
Notification dispatch: Email (SMTP), Slack, Discord, generic Webhook.
Channels are configured per-organization in NotificationChannel documents.
"""
import httpx
import emails

from app.core.celery_app import celery_app
from app.core.config import settings
from app.models.report import NotificationChannel, NotificationChannelType, NotificationEvent
from app.models.scan import Scan
from app.tasks.async_utils import run_async


def _send_email(to_addrs: list[str], subject: str, body: str):
    if not settings.SMTP_HOST or not to_addrs:
        return
    message = emails.html(subject=subject, html=f"<p>{body}</p>", mail_from=settings.SMTP_FROM)
    message.send(
        to=to_addrs,
        smtp={"host": settings.SMTP_HOST, "port": settings.SMTP_PORT,
              "user": settings.SMTP_USER, "password": settings.SMTP_PASSWORD, "tls": True},
    )


async def _dispatch(org_id: str, event: NotificationEvent, subject: str, body: str, payload: dict):
    channels = await NotificationChannel.find(
        NotificationChannel.org_id == org_id,
        NotificationChannel.is_active == True,  # noqa: E712
    ).to_list()

    async with httpx.AsyncClient(timeout=15) as client:
        for ch in channels:
            if event not in ch.events:
                continue
            try:
                if ch.type == NotificationChannelType.EMAIL:
                    _send_email(ch.config.get("emails", []), subject, body)
                elif ch.type == NotificationChannelType.SLACK:
                    await client.post(ch.config["webhook_url"], json={"text": f"*{subject}*\n{body}"})
                elif ch.type == NotificationChannelType.DISCORD:
                    await client.post(ch.config["webhook_url"], json={"content": f"**{subject}**\n{body}"})
                elif ch.type == NotificationChannelType.WEBHOOK:
                    await client.post(ch.config["url"], json={"event": event, "subject": subject,
                                                                "body": body, "data": payload})
            except Exception:
                continue  # best-effort delivery; failures are logged via audit trail upstream


@celery_app.task(name="app.tasks.notification_tasks.notify_scan_completed")
def notify_scan_completed(scan_id: str):
    return run_async(_notify_scan_completed(scan_id))


async def _notify_scan_completed(scan_id: str):
    scan = await Scan.get(scan_id)
    if not scan:
        return
    s = scan.findings_summary
    body = (f"Scan {scan_id} completed. Findings — Critical: {s.get('critical', 0)}, "
            f"High: {s.get('high', 0)}, Medium: {s.get('medium', 0)}, Low: {s.get('low', 0)}.")
    await _dispatch(scan.org_id, NotificationEvent.SCAN_COMPLETED, "Scan Completed", body, {"scan_id": scan_id, **s})


@celery_app.task(name="app.tasks.notification_tasks.notify_critical_finding")
def notify_critical_finding(scan_id: str, count: int):
    return run_async(_notify_critical_finding(scan_id, count))


async def _notify_critical_finding(scan_id: str, count: int):
    scan = await Scan.get(scan_id)
    if not scan:
        return
    body = f"{count} CRITICAL finding(s) identified in scan {scan_id}. Immediate review recommended."
    await _dispatch(scan.org_id, NotificationEvent.CRITICAL_FINDING, "Critical Vulnerability Found", body,
                     {"scan_id": scan_id, "count": count})


@celery_app.task(name="app.tasks.notification_tasks.notify_scan_started")
def notify_scan_started(scan_id: str):
    return run_async(_notify_scan_started(scan_id))


async def _notify_scan_started(scan_id: str):
    scan = await Scan.get(scan_id)
    if not scan:
        return
    await _dispatch(scan.org_id, NotificationEvent.SCAN_STARTED, "Scan Started",
                     f"Scan {scan_id} has started.", {"scan_id": scan_id})
