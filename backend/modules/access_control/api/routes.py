"""
门禁模块 API 路由。
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from shared.auth import get_current_user
from shared.permissions import require_management, require_staff
from modules.access_control.schemas import (
    AccessPointCreate, AccessPointResponse, AccessPointListResponse,
    AccessPermissionCreate, AccessPermissionResponse,
    AccessLogResponse, AccessLogListResponse,
    VisitorPassCreate, VisitorPassResponse,
)
from modules.access_control.use_cases.manage_access import (
    create_access_point, list_access_points,
    create_access_permission, list_access_permissions, revoke_access_permission,
    list_access_logs,
    create_visitor_pass, list_visitor_passes,
)

router = APIRouter()


# ===== 门禁点位 =====

@router.post("/points", response_model=AccessPointResponse, status_code=201)
async def api_create_point(
    data: AccessPointCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await create_access_point(db, data)


@router.get("/points", response_model=AccessPointListResponse)
async def api_list_points(
    community_id: str | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await list_access_points(db, community_id=community_id, page=page, size=size)


# ===== 门禁权限 =====

@router.post("/permissions", response_model=AccessPermissionResponse, status_code=201)
async def api_create_permission(
    data: AccessPermissionCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await create_access_permission(db, data)


@router.get("/permissions", response_model=list[AccessPermissionResponse])
async def api_list_permissions(
    user_id: str | None = None,
    access_point_id: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await list_access_permissions(db, user_id=user_id, access_point_id=access_point_id)


@router.delete("/permissions/{permission_id}", response_model=AccessPermissionResponse)
async def api_revoke_permission(
    permission_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await revoke_access_permission(db, permission_id)


# ===== 开门记录 =====

@router.get("/logs", response_model=AccessLogListResponse)
async def api_list_logs(
    access_point_id: str | None = None,
    is_anomaly: bool | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await list_access_logs(
        db, access_point_id=access_point_id, is_anomaly=is_anomaly, page=page, size=size,
    )


# ===== 访客通行证 =====

@router.post("/visitors", response_model=VisitorPassResponse, status_code=201)
async def api_create_visitor_pass(
    data: VisitorPassCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await create_visitor_pass(db, data, inviter_id=user["user_id"])


@router.get("/visitors", response_model=list[VisitorPassResponse])
async def api_list_visitor_passes(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await list_visitor_passes(db, inviter_id=user["user_id"])
