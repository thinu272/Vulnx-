from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel

from app.models.scan import ScanType, ScannerName, ScanStatus, ScheduleFrequency


class ScanCreate(BaseModel):
    asset_id: str
    scan_type: ScanType
    scanners: Optional[List[ScannerName]] = None  # falls back to scan_type.default_scanners
    options: Dict = {}
    schedule_frequency: ScheduleFrequency = ScheduleFrequency.ONCE
    schedule_cron: Optional[str] = None  # required if frequency != once


class ScanOut(BaseModel):
    id: str
    asset_id: str
    scan_type: str
    scanners: List[str]
    status: str
    progress_percent: int
    findings_summary: Dict[str, int]
    started_at: Optional[datetime]
    finished_at: Optional[datetime]
    created_at: datetime
