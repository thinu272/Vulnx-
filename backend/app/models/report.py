"""
Report, Notification, AuditLog document models.
"""
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional

from beanie import Document, Indexed
from pydantic import Field


class ReportFormat(str, Enum):
    PDF = "pdf"
    XLSX = "xlsx"
    CSV = "csv"
    JSON = "json"


class Report(Document):
    org_id: Indexed(str)
    scan_id: Indexed(str)
    format: ReportFormat
    object_key: str  # MinIO key
    download_url: Optional[str] = None
    generated_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "reports"

    class Config:
        use_enum_values = True


class NotificationChannelType(str, Enum):
    EMAIL = "email"
    SLACK = "slack"
    DISCORD = "discord"
    WEBHOOK = "webhook"


class NotificationEvent(str, Enum):
    SCAN_STARTED = "scan_started"
    SCAN_COMPLETED = "scan_completed"
    CRITICAL_FINDING = "critical_vulnerability_found"
    REPORT_GENERATED = "report_generated"


class NotificationChannel(Document):
    org_id: Indexed(str)
    type: NotificationChannelType
    name: str
    config: Dict = Field(default_factory=dict)  # e.g. {"webhook_url": "...", "emails": [...]}
    events: List[NotificationEvent] = Field(default_factory=list)
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "notification_channels"

    class Config:
        use_enum_values = True


class AuditLog(Document):
    org_id: Indexed(str)
    user_id: Optional[str] = None
    action: str  # e.g. "scan.create", "user.login", "finding.update_status"
    resource_type: str
    resource_id: Optional[str] = None
    ip_address: Optional[str] = None
    metadata: Dict = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "audit_logs"

    class Config:
        use_enum_values = True
