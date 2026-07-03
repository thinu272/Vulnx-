"""Notification channel CRUD + test dispatch endpoint."""
from fastapi import APIRouter, Depends, HTTPException
from app.core.security import get_current_user, require_role, CurrentUser, UserRole
from app.models.report import NotificationChannel, NotificationEvent
from app.schemas.notification import NotificationChannelCreate, NotificationTestRequest
import httpx

router = APIRouter()


@router.get("")
async def list_channels(user: CurrentUser = Depends(get_current_user)):
    channels = await NotificationChannel.find(NotificationChannel.org_id == user.org_id).to_list()
    return [{"id": str(c.id), "type": c.type, "name": c.name, "events": c.events, "is_active": c.is_active} for c in channels]


@router.post("", status_code=201)
async def create_channel(
    payload: NotificationChannelCreate,
    user: CurrentUser = Depends(require_role(UserRole.ADMIN)),
):
    ch = NotificationChannel(org_id=user.org_id, **payload.model_dump())
    await ch.insert()
    return {"id": str(ch.id), "name": ch.name}


@router.delete("/{channel_id}", status_code=204)
async def delete_channel(channel_id: str, user: CurrentUser = Depends(require_role(UserRole.ADMIN))):
    ch = await NotificationChannel.get(channel_id)
    if not ch or ch.org_id != user.org_id:
        raise HTTPException(404, "Channel not found")
    await ch.delete()


@router.post("/test")
async def test_channel(
    payload: NotificationTestRequest,
    user: CurrentUser = Depends(require_role(UserRole.ADMIN)),
):
    ch = await NotificationChannel.get(payload.channel_id)
    if not ch or ch.org_id != user.org_id:
        raise HTTPException(404, "Channel not found")

    msg = "VulnX test notification — your channel is configured correctly."
    async with httpx.AsyncClient(timeout=10) as client:
        if ch.type == "slack":
            resp = await client.post(ch.config["webhook_url"], json={"text": msg})
            return {"ok": resp.status_code == 200}
        elif ch.type == "discord":
            resp = await client.post(ch.config["webhook_url"], json={"content": msg})
            return {"ok": resp.status_code in (200, 204)}
        elif ch.type == "webhook":
            resp = await client.post(ch.config["url"], json={"message": msg})
            return {"ok": resp.status_code < 300}
        elif ch.type == "email":
            return {"ok": False, "detail": "Use SMTP settings page to test email delivery"}
    return {"ok": False}
