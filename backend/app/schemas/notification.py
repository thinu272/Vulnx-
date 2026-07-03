from typing import Dict, List

from pydantic import BaseModel

from app.models.report import NotificationChannelType, NotificationEvent


class NotificationChannelCreate(BaseModel):
    type: NotificationChannelType
    name: str
    config: Dict
    events: List[NotificationEvent]


class NotificationTestRequest(BaseModel):
    channel_id: str
