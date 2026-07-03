from datetime import datetime

from pydantic import BaseModel

from app.models.report import ReportFormat


class ReportGenerateRequest(BaseModel):
    scan_id: str
    format: ReportFormat


class ReportOut(BaseModel):
    id: str
    scan_id: str
    format: str
    created_at: datetime
