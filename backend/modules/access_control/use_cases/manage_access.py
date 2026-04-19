"""
门禁管理用例。
"""

import secrets

from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from modules.access_control.domain.models import (
    AccessPoint, AccessPermission, AccessLog, VisitorPass,
)
from modules.access_control.schemas import (
    AccessPointCreate, AccessPermissionCreate, VisitorPassCreate,
)
from shared.utils import deterministic_hash


# ===== 门禁点位 =====

async def create_access_point(db: AsyncSession, data: AccessPointCreate) -> AccessPoint:
    point = AccessPoint(**data.model_dump())
    db.add(point)
    await db.flush()
    await db.refresh(point)
    return point


async def list_access_points(
    db: AsyncSession, *, community_id: str | None = None, page: int = 1, size: int = 20,
):
    query = select(AccessPoint)
    count_query = select(func.count()).select_from(AccessPoint)

    if community_id:
        query = query.where(AccessPoint.community_id == community_id)
        count_query = count_query.where(AccessPoint.community_id == community_id)

    total = await db.scalar(count_query)
    result = await db.execute(
        query.order_by(AccessPoint.created_at.desc()).offset((page - 1) * size).limit(size)
    )
    return {"items": result.scalars().all(), "total": total or 0}


# ===== 门禁权限 =====

async def create_access_permission(db: AsyncSession, data: AccessPermissionCreate) -> AccessPermission:
    """创建门禁权限(幂等)。"""
    idem_key = deterministic_hash(
        f"{data.user_id}:{data.access_point_id}:{data.permission_type}"
    )

    existing = await db.scalar(
        select(AccessPermission.id).where(AccessPermission.idempotency_key == idem_key)
    )
    if existing:
        perm = await db.get(AccessPermission, existing)
        # 更新有效期
        perm.valid_from = data.valid_from
        perm.valid_until = data.valid_until
        perm.is_active = True
        await db.flush()
        await db.refresh(perm)
        return perm

    perm = AccessPermission(**data.model_dump(), idempotency_key=idem_key)
    db.add(perm)
    await db.flush()
    await db.refresh(perm)
    return perm


async def list_access_permissions(
    db: AsyncSession, *, user_id: str | None = None, access_point_id: str | None = None,
):
    query = select(AccessPermission).where(AccessPermission.is_active == True)
    if user_id:
        query = query.where(AccessPermission.user_id == user_id)
    if access_point_id:
        query = query.where(AccessPermission.access_point_id == access_point_id)
    result = await db.execute(query.order_by(AccessPermission.created_at.desc()))
    return result.scalars().all()


async def revoke_access_permission(db: AsyncSession, permission_id: str) -> AccessPermission:
    perm = await db.get(AccessPermission, permission_id)
    if not perm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="权限不存在")
    perm.is_active = False
    await db.flush()
    await db.refresh(perm)
    return perm


# ===== 开门记录 =====

async def list_access_logs(
    db: AsyncSession, *, access_point_id: str | None = None,
    is_anomaly: bool | None = None, page: int = 1, size: int = 20,
):
    query = select(AccessLog)
    count_query = select(func.count()).select_from(AccessLog)

    if access_point_id:
        query = query.where(AccessLog.access_point_id == access_point_id)
        count_query = count_query.where(AccessLog.access_point_id == access_point_id)
    if is_anomaly is not None:
        query = query.where(AccessLog.is_anomaly == is_anomaly)
        count_query = count_query.where(AccessLog.is_anomaly == is_anomaly)

    total = await db.scalar(count_query)
    result = await db.execute(
        query.order_by(AccessLog.created_at.desc()).offset((page - 1) * size).limit(size)
    )
    return {"items": result.scalars().all(), "total": total or 0}


# ===== 访客通行证 =====

async def create_visitor_pass(
    db: AsyncSession, data: VisitorPassCreate, inviter_id: str,
) -> VisitorPass:
    pass_code = secrets.token_urlsafe(16)
    visitor_pass = VisitorPass(
        **data.model_dump(),
        inviter_id=inviter_id,
        pass_code=pass_code,
    )
    db.add(visitor_pass)
    await db.flush()
    await db.refresh(visitor_pass)
    return visitor_pass


async def list_visitor_passes(db: AsyncSession, *, inviter_id: str | None = None):
    query = select(VisitorPass)
    if inviter_id:
        query = query.where(VisitorPass.inviter_id == inviter_id)
    result = await db.execute(query.order_by(VisitorPass.created_at.desc()))
    return result.scalars().all()
