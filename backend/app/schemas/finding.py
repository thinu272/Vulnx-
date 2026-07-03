from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel

from app.models.finding import FindingStatus


class FindingOut(BaseModel):
    id: str
    scan_id: str
    asset_id: str
    scanner: str
    title: str
    severity: str
    cvss_score: Optional[float]
    cwe: Optional[str]
    cve: Optional[str]
    description: str
    evidence: str
    recommendation: str
    references: List[str]
    screenshot_url: Optional[str]
    status: str
    created_at: datetime


class FindingStatusUpdate(BaseModel):
    status: FindingStatus
