"""
Scan-related document models: ScanProfile (reusable config), Scan (a run),
and per-scanner ScanJob (one Celery task execution within a Scan).
"""
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional

from beanie import Document, Indexed
from pydantic import Field


class ScannerName(str, Enum):
    ZAP = "owasp_zap"
    NMAP = "nmap"
    NUCLEI = "nuclei"
    OPENVAS = "openvas"
    SSLYZE = "sslyze"
    WHATWEB = "whatweb"
    SUBFINDER = "subfinder"
    ASSETFINDER = "assetfinder"
    HTTPX = "httpx"
    DNSX = "dnsx"
    NAABU = "naabu"
    NIKTO = "nikto"
    GOBUSTER = "gobuster"


class ScanType(str, Enum):
    PASSIVE_WEB = "passive_web"
    ACTIVE_WEB = "active_web"
    NETWORK_VULN = "network_vuln"
    SSL_SCAN = "ssl_scan"
    PORT_SCAN = "port_scan"
    API_SCAN = "api_scan"
    TECH_DETECTION = "tech_detection"
    DNS_ENUM = "dns_enum"
    SUBDOMAIN_ENUM = "subdomain_enum"

    @property
    def default_scanners(self) -> List[str]:
        return {
            ScanType.PASSIVE_WEB: [ScannerName.ZAP, ScannerName.HTTPX, ScannerName.WHATWEB],
            ScanType.ACTIVE_WEB: [ScannerName.ZAP, ScannerName.NUCLEI, ScannerName.NIKTO],
            ScanType.NETWORK_VULN: [ScannerName.NMAP, ScannerName.OPENVAS],
            ScanType.SSL_SCAN: [ScannerName.SSLYZE],
            ScanType.PORT_SCAN: [ScannerName.NMAP, ScannerName.NAABU],
            ScanType.API_SCAN: [ScannerName.ZAP, ScannerName.NUCLEI],
            ScanType.TECH_DETECTION: [ScannerName.WHATWEB, ScannerName.HTTPX],
            ScanType.DNS_ENUM: [ScannerName.DNSX],
            ScanType.SUBDOMAIN_ENUM: [ScannerName.SUBFINDER, ScannerName.ASSETFINDER, ScannerName.HTTPX],
        }.get(self, [])


class ScanStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    STOPPED = "stopped"


class ScheduleFrequency(str, Enum):
    ONCE = "once"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"


class ScanProfile(Document):
    """A reusable named configuration: scan type + scanner selection + options."""

    org_id: Indexed(str)
    name: str
    scan_type: ScanType
    scanners: List[ScannerName]
    options: Dict = Field(default_factory=dict)  # e.g. {"auth_header": "...", "depth": 3}
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "scan_profiles"

    class Config:
        use_enum_values = True


class ScanJob(Document):
    """One scanner's execution within a parent Scan. Maps 1:1 to a Celery task."""

    org_id: Indexed(str)
    scan_id: Indexed(str)
    scanner: ScannerName
    status: ScanStatus = ScanStatus.QUEUED
    celery_task_id: Optional[str] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    raw_output_path: Optional[str] = None  # MinIO object key
    findings_count: int = 0
    error_message: Optional[str] = None
    log_lines: List[str] = Field(default_factory=list)

    class Settings:
        name = "scan_jobs"

    class Config:
        use_enum_values = True


class Scan(Document):
    org_id: Indexed(str)
    asset_id: Indexed(str)
    scan_type: ScanType
    scanners: List[ScannerName]
    status: ScanStatus = ScanStatus.QUEUED
    progress_percent: int = 0
    schedule_frequency: ScheduleFrequency = ScheduleFrequency.ONCE
    schedule_cron: Optional[str] = None  # set when frequency != once
    options: Dict = Field(default_factory=dict)
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    findings_summary: Dict[str, int] = Field(
        default_factory=lambda: {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0}
    )
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "scans"

    class Config:
        use_enum_values = True
