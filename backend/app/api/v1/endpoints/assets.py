"""
Asset management endpoints (CRUD + stats).
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from app.core.security import get_current_user, require_role, CurrentUser, UserRole
from app.models.asset import Asset, AssetType
from app.schemas.asset import AssetCreate, AssetOut
from app.services.audit import audit_log
from datetime import datetime

router = APIRouter()


def _asset_out(a: Asset) -> dict:
    return {
        "id": str(a.id), "name": a.name, "type": a.type, "value": a.value,
        "owner": a.owner, "tags": a.tags, "technologies": a.technologies,
        "risk_score": a.risk_score, "last_scan_at": a.last_scan_at, "created_at": a.created_at,
    }


@router.get("", response_model=List[AssetOut])
async def list_assets(
    type: Optional[AssetType] = None,
    tag: Optional[str] = None,
    page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
    user: CurrentUser = Depends(get_current_user),
):
    q = Asset.find(Asset.org_id == user.org_id, Asset.is_active == True)
    if type:
        q = q.find(Asset.type == type)
    assets = await q.skip((page - 1) * size).limit(size).to_list()
    return [_asset_out(a) for a in assets if (tag is None or tag in a.tags)]


@router.post("", status_code=201, response_model=AssetOut)
async def create_asset(
    payload: AssetCreate,
    user: CurrentUser = Depends(require_role(UserRole.SECURITY_ANALYST)),
):
    asset = Asset(**payload.model_dump(), org_id=user.org_id, created_by=user.user_id)
    await asset.insert()
    await audit_log(user.org_id, "asset.create", "asset", user_id=user.user_id, resource_id=str(asset.id))
    return _asset_out(asset)


@router.get("/{asset_id}", response_model=AssetOut)
async def get_asset(asset_id: str, user: CurrentUser = Depends(get_current_user)):
    asset = await Asset.get(asset_id)
    if not asset or asset.org_id != user.org_id:
        raise HTTPException(404, "Asset not found")
    return _asset_out(asset)


@router.put("/{asset_id}", response_model=AssetOut)
async def update_asset(
    asset_id: str, payload: AssetCreate,
    user: CurrentUser = Depends(require_role(UserRole.SECURITY_ANALYST)),
):
    asset = await Asset.get(asset_id)
    if not asset or asset.org_id != user.org_id:
        raise HTTPException(404, "Asset not found")
    for k, v in payload.model_dump().items():
        setattr(asset, k, v)
    asset.updated_at = datetime.utcnow()
    await asset.save()
    await audit_log(user.org_id, "asset.update", "asset", user_id=user.user_id, resource_id=asset_id)
    return _asset_out(asset)


@router.delete("/{asset_id}", status_code=204)
async def delete_asset(
    asset_id: str,
    user: CurrentUser = Depends(require_role(UserRole.ADMIN)),
):
    asset = await Asset.get(asset_id)
    if not asset or asset.org_id != user.org_id:
        raise HTTPException(404, "Asset not found")
    asset.is_active = False
    await asset.save()
    await audit_log(user.org_id, "asset.delete", "asset", user_id=user.user_id, resource_id=asset_id)
