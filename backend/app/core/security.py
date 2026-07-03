"""
Authentication & RBAC primitives.
"""
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")


class UserRole(str, Enum):
    ADMIN = "admin"
    SECURITY_ANALYST = "security_analyst"
    AUDITOR = "auditor"
    VIEWER = "viewer"


# Role hierarchy used for coarse-grained permission checks.
ROLE_RANK = {
    UserRole.VIEWER: 0,
    UserRole.AUDITOR: 1,
    UserRole.SECURITY_ANALYST: 2,
    UserRole.ADMIN: 3,
}


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def _create_token(subject: str, minutes: int, token_type: str, extra: Optional[dict] = None) -> str:
    payload = {"sub": subject, "exp": datetime.utcnow() + timedelta(minutes=minutes), "type": token_type}
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_access_token(subject: str, org_id: str, role: str) -> str:
    return _create_token(
        subject, settings.ACCESS_TOKEN_EXPIRE_MINUTES, "access", {"org_id": org_id, "role": role}
    )


def create_refresh_token(subject: str) -> str:
    return _create_token(subject, settings.REFRESH_TOKEN_EXPIRE_MINUTES, "refresh")


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


class CurrentUser:
    """Lightweight context object decoded from the JWT, avoiding an extra DB hit on every request."""

    def __init__(self, user_id: str, org_id: str, role: UserRole):
        self.user_id = user_id
        self.org_id = org_id
        self.role = role


async def get_current_user(token: str = Depends(oauth2_scheme)) -> CurrentUser:
    payload = decode_token(token)
    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid token type")
    user_id, org_id, role = payload.get("sub"), payload.get("org_id"), payload.get("role")
    if not user_id or not org_id or not role:
        raise HTTPException(status_code=401, detail="Malformed token")
    return CurrentUser(user_id=user_id, org_id=org_id, role=UserRole(role))


def require_role(minimum: UserRole):
    """Dependency factory: caller's role rank must be >= the minimum required rank."""

    def checker(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if ROLE_RANK[user.role] < ROLE_RANK[minimum]:
            raise HTTPException(status_code=403, detail="Insufficient permissions for this action")
        return user

    return checker
