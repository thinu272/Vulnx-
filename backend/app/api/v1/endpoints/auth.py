"""
Authentication endpoints: register (creates org + first admin user), login,
token refresh.
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.core.config import settings
from app.core.security import (create_access_token, create_refresh_token, decode_token,
                                get_password_hash, verify_password)
from app.models.user import User, Organization, UserRole
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, RefreshRequest
from app.services.audit import audit_log
from slugify import slugify

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)


@router.post("/register", response_model=TokenResponse, status_code=201)
@limiter.limit("10/minute")
async def register(payload: RegisterRequest, request: Request):
    if await User.find_one(User.email == payload.email):
        raise HTTPException(status_code=409, detail="A user with this email already exists")

    org = Organization(name=payload.org_name, slug=slugify(payload.org_name))
    await org.insert()

    user = User(
        email=payload.email, hashed_password=get_password_hash(payload.password),
        full_name=payload.full_name, org_id=str(org.id), role=UserRole.ADMIN,
    )
    await user.insert()
    await audit_log(str(org.id), "user.register", "user", user_id=str(user.id),
                     ip_address=request.client.host if request.client else None)

    return TokenResponse(
        access_token=create_access_token(str(user.id), str(org.id), user.role),
        refresh_token=create_refresh_token(str(user.id)),
    )


@router.post("/login", response_model=TokenResponse)
@limiter.limit("20/minute")
async def login(payload: LoginRequest, request: Request):
    user = await User.find_one(User.email == payload.email)
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account disabled")

    from datetime import datetime
    user.last_login = datetime.utcnow()
    await user.save()
    await audit_log(user.org_id, "user.login", "user", user_id=str(user.id),
                     ip_address=request.client.host if request.client else None)

    return TokenResponse(
        access_token=create_access_token(str(user.id), user.org_id, user.role),
        refresh_token=create_refresh_token(str(user.id)),
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(payload: RefreshRequest):
    decoded = decode_token(payload.refresh_token)
    if decoded.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid token type")
    user = await User.get(decoded["sub"])
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive")
    return TokenResponse(
        access_token=create_access_token(str(user.id), user.org_id, user.role),
        refresh_token=create_refresh_token(str(user.id)),
    )
