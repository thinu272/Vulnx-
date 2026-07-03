from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel

from app.models.asset import AssetType


class AssetCreate(BaseModel):
    name: str
    type: AssetType
    value: str
    owner: Optional[str] = None
    tags: List[str] = []


class AssetOut(BaseModel):
    id: str
    name: str
    type: str
    value: str
    owner: Optional[str]
    tags: List[str]
    technologies: List[str]
    risk_score: float
    last_scan_at: Optional[datetime]
    created_at: datetime
