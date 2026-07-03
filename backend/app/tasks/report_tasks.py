"""
Report generation Celery task: pulls scan + asset + findings from MongoDB,
builds the requested format, and persists the artifact to MinIO.
"""
from app.core.celery_app import celery_app
from app.models.scan import Scan
from app.models.asset import Asset
from app.models.finding import Finding
from app.models.report import Report, ReportFormat
from app.reporting.excel_report import build_excel_report
from app.reporting.pdf_report import build_pdf_report
from app.reporting.csv_report import build_csv_report
from app.reporting.json_report import build_json_report
from app.services.storage import upload_bytes
from app.core.config import settings
from app.tasks.async_utils import run_async
from app.tasks.notification_tasks import _dispatch
from app.models.report import NotificationEvent

BUILDERS = {
    ReportFormat.XLSX: ("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                         lambda scan, asset, findings: build_excel_report(scan, asset, findings)),
    ReportFormat.PDF: ("application/pdf", lambda scan, asset, findings: build_pdf_report(scan, asset, findings)),
    ReportFormat.CSV: ("text/csv", lambda scan, asset, findings: build_csv_report(findings)),
    ReportFormat.JSON: ("application/json", lambda scan, asset, findings: build_json_report(scan, asset, findings)),
}


@celery_app.task(name="app.tasks.report_tasks.generate_report")
def generate_report(scan_id: str, fmt: str, generated_by: str):
    return run_async(_generate_report(scan_id, fmt, generated_by))


async def _generate_report(scan_id: str, fmt: str, generated_by: str) -> str:
    scan = await Scan.get(scan_id)
    asset = await Asset.get(scan.asset_id)
    findings = [f.dict() for f in await Finding.find(Finding.scan_id == scan_id).to_list()]

    report_format = ReportFormat(fmt)
    content_type, builder = BUILDERS[report_format]
    data = builder(scan.dict(), asset.dict(), findings)

    object_key = f"{scan.org_id}/{scan_id}/report.{report_format.value}"
    upload_bytes(settings.MINIO_BUCKET_REPORTS, object_key, data, content_type)

    report = Report(org_id=scan.org_id, scan_id=scan_id, format=report_format,
                     object_key=object_key, generated_by=generated_by)
    await report.insert()

    await _dispatch(scan.org_id, NotificationEvent.REPORT_GENERATED, "Report Generated",
                     f"{report_format.value.upper()} report ready for scan {scan_id}.",
                     {"scan_id": scan_id, "report_id": str(report.id)})

    return str(report.id)
