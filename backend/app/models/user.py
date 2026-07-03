"""
Beanie ODM documents: Organization, User.
"""
from datetime import datetime
from typing import Optional

from beanie import Document, Indexed
from pydantic import EmailStr, Field

from app.core.security import UserRole


class Organization(Document):
    name: str
    slug: Indexed(str, unique=True)
    plan: str = "free"
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "organizations"


class User(Document):
    email: Indexed(EmailStr, unique=True)
    hashed_password: str
    full_name: str
    org_id: str
    role: UserRole = UserRole.VIEWER
    is_active: bool = True
    is_email_verified: bool = False
    last_login: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "users"

    class Config:
        use_enum_values = True
