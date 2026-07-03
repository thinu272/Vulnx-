"""
Finding document model: normalized vulnerability output from any scanner.
"""
from datetime import datetime
from enum import Enum
from typing import List, Optional

from beanie import Document, Indexed
from pydantic import Field


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class FindingStatus(str, Enum):
    OPEN = "open"
    CONFIRMED = "confirmed"
    FIXED = "fixed"
    IGNORED = "ignored"
    FALSE_POSITIVE = "false_positive"


class Finding(Document):
    org_id: Indexed(str)
    scan_id: Indexed(str)
    asset_id: Indexed(str)
    scanner: str

    title: str
    severity: Severity
    cvss_score: Optional[float] = None
    cwe: Optional[str] = None
    cve: Optional[str] = None

    description: str = ""
    evidence: str = ""
    recommendation: str = ""
    references: List[str] = Field(default_factory=list)
    screenshot_url: Optional[str] = None  # MinIO object URL

    # Extra structured data scanner-specific (open ports, host, url, etc.)
    metadata: dict = Field(default_factory=dict)

    status: FindingStatus = FindingStatus.OPEN
    assigned_to: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "findings"

    class Config:
        use_enum_values = True


SEVERITY_WEIGHT = {
    Severity.CRITICAL: 10.0,
    Severity.HIGH: 7.0,
    Severity.MEDIUM: 4.0,
    Severity.LOW: 1.5,
    Severity.INFO: 0.0,
}
