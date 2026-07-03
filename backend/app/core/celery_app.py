"""
Celery application: async scan execution + Celery Beat for scheduled scans.
"""
import logging
from celery import Celery

from app.core.config import settings

logger = logging.getLogger(__name__)

try:
    celery_app = Celery(
        "vulnx",
        broker=settings.CELERY_BROKER_URL,
        backend=settings.CELERY_RESULT_BACKEND,
        include=["app.tasks.scan_tasks", "app.tasks.report_tasks", "app.tasks.notification_tasks"],
    )

    celery_app.conf.update(
        task_serializer="json",
        accept_content=["json"],
        result_serializer="json",
        timezone="UTC",
        enable_utc=True,
        task_track_started=True,
        task_acks_late=True,
        worker_prefetch_multiplier=1,
        task_soft_time_limit=settings.SCAN_HARD_TIMEOUT_SECONDS - 60,
        task_time_limit=settings.SCAN_HARD_TIMEOUT_SECONDS,
        beat_schedule={
            # Celery Beat polls this every minute to dispatch any due scheduled scans
            # (one-time/daily/weekly/monthly), driven by Scan.schedule_cron stored in Mongo.
            "dispatch-scheduled-scans": {
                "task": "app.tasks.scan_tasks.dispatch_scheduled_scans",
                "schedule": 60.0,
            },
        },
    )
    logger.info("[OK] Celery initialized successfully")
except Exception as e:
    logger.warning(f"[WARN] Celery initialization failed: {e}")
    logger.warning("[WARN] Async tasks will not be available in development mode")
    # Create a dummy Celery app for development
    celery_app = Celery("vulnx")
