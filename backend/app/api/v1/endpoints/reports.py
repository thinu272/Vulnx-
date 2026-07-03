"""
Report generation & download endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
import io

from app.core.security import get_current_user, require_role, CurrentUser, UserRole
from app.models.report import Report, ReportFormat
from app.models.scan import Scan
from app.schemas.report import ReportGenerateRequest, ReportOut
from app.services.storage import download_bytes, get_presigned_url
from app.core.config import settings
from app.tasks.report_tasks import generate_report

router = APIRouter()

MIME = {
    ReportFormat.PDF: "application/pdf",
    ReportFormat.XLSX: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ReportFormat.CSV: "text/csv",
    ReportFormat.JSON: "application/json",
}


@router.post("/generate", status_code=202)
async def request_report(
    payload: ReportGenerateRequest,
    user: CurrentUser = Depends(require_role(UserRole.SECURITY_ANALYST)),
):
    scan = await Scan.get(payload.scan_id)
    if not scan or scan.org_id != user.org_id:
        raise HTTPException(404, "Scan not found")
    if scan.status != "completed":
        raise HTTPException(400, "Report can only be generated for completed scans")

    task = generate_report.delay(payload.scan_id, payload.format.value, user.user_id)
    return {"task_id": task.id, "message": "Report generation queued"}


@router.get("", response_model=list[ReportOut])
async def list_reports(user: CurrentUser = Depends(get_current_user)):
    reports = await Report.find(Report.org_id == user.org_id).sort(-Report.created_at).limit(50).to_list()
    return [
        {"id": str(r.id), "scan_id": r.scan_id, "format": r.format, "created_at": r.created_at}
        for r in reports
    ]


@router.get("/{report_id}/download")
async def download_report(report_id: str, user: CurrentUser = Depends(get_current_user)):
    report = await Report.get(report_id)
    if not report or report.org_id != user.org_id:
        raise HTTPException(404, "Report not found")
    data = download_bytes(settings.MINIO_BUCKET_REPORTS, report.object_key)
    fmt = ReportFormat(report.format)
    ext = fmt.value
    return StreamingResponse(
        io.BytesIO(data),
        media_type=MIME.get(fmt, "application/octet-stream"),
        headers={"Content-Disposition": f'attachment; filename="vulnx-report-{report.scan_id}.{ext}"'},
    )


@router.get("/{report_id}/url")
async def get_presigned_download_url(report_id: str, user: CurrentUser = Depends(get_current_user)):
    report = await Report.get(report_id)
    if not report or report.org_id != user.org_id:
        raise HTTPException(404, "Report not found")
    url = get_presigned_url(settings.MINIO_BUCKET_REPORTS, report.object_key)
    return {"url": url}
