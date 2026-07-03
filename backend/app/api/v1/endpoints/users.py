"""User management: list org members, invite, update role, deactivate."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from app.core.security import get_current_user, require_role, CurrentUser, UserRole, get_password_hash
from app.models.user import User

router = APIRouter()

class UserInvite(BaseModel):
    email: EmailStr
    full_name: str
    role: UserRole = UserRole.VIEWER

class RoleUpdate(BaseModel):
    role: UserRole


@router.get("/me")
async def get_me(user: CurrentUser = Depends(get_current_user)):
    u = await User.get(user.user_id)
    if not u:
        raise HTTPException(404, "User not found")
    return {"id": str(u.id), "email": u.email, "full_name": u.full_name,
            "role": u.role, "org_id": u.org_id, "last_login": u.last_login}


@router.get("")
async def list_users(user: CurrentUser = Depends(require_role(UserRole.ADMIN))):
    members = await User.find(User.org_id == user.org_id).to_list()
    return [{"id": str(m.id), "email": m.email, "full_name": m.full_name,
             "role": m.role, "is_active": m.is_active, "last_login": m.last_login} for m in members]


@router.post("/invite", status_code=201)
async def invite_user(payload: UserInvite, admin: CurrentUser = Depends(require_role(UserRole.ADMIN))):
    if await User.find_one(User.email == payload.email):
        raise HTTPException(409, "Email already registered")
    import secrets
    temp_pwd = secrets.token_urlsafe(16)
    user = User(
        email=payload.email, full_name=payload.full_name, role=payload.role,
        org_id=admin.org_id, hashed_password=get_password_hash(temp_pwd),
    )
    await user.insert()
    return {"id": str(user.id), "temp_password": temp_pwd,
            "note": "Share temp_password securely; user must change on first login."}


@router.patch("/{user_id}/role")
async def update_role(user_id: str, payload: RoleUpdate, admin: CurrentUser = Depends(require_role(UserRole.ADMIN))):
    user = await User.get(user_id)
    if not user or user.org_id != admin.org_id:
        raise HTTPException(404, "User not found")
    user.role = payload.role
    await user.save()
    return {"id": user_id, "role": user.role}


@router.delete("/{user_id}", status_code=204)
async def deactivate_user(user_id: str, admin: CurrentUser = Depends(require_role(UserRole.ADMIN))):
    user = await User.get(user_id)
    if not user or user.org_id != admin.org_id:
        raise HTTPException(404, "User not found")
    if user_id == admin.user_id:
        raise HTTPException(400, "Cannot deactivate yourself")
    user.is_active = False
    await user.save()
