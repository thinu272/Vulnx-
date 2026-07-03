"""
Asset / Target document model.
Represents anything that can be scanned: website, domain, IP, CIDR, cloud asset, API endpoint.
"""
from datetime import datetime
from enum import Enum
from typing import List, Optional

from beanie import Document, Indexed
from pydantic import Field


class AssetType(str, Enum):
    WEBSITE = "website"
    DOMAIN = "domain"
    IP_ADDRESS = "ip_address"
    CIDR = "cidr"
    CLOUD_ASSET = "cloud_asset"
    API_ENDPOINT = "api_endpoint"


class Asset(Document):
    org_id: Indexed(str)
    name: str
    type: AssetType
    value: str  # e.g. "https://example.com", "example.com", "10.0.0.5", "10.0.0.0/24"
    owner: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    technologies: List[str] = Field(default_factory=list)
    risk_score: float = 0.0
    last_scan_at: Optional[datetime] = None
    is_active: bool = True
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "assets"

    class Config:
        use_enum_values = True
