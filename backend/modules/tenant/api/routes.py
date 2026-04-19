"""
租客模块 API 路由。
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from shared.auth import get_current_user
from shared.permissions import require_management, require_staff
from modules.tenant.schemas import (
    TenantCreate, TenantResponse, TenantListResponse,
    LeaseCreate, LeaseResponse, LeaseListResponse,
    CheckInOutCreate, CheckInOutResponse,
    VoteTopicCreate, VoteTopicResponse,
    CastVoteRequest,
    BlacklistCreate, BlacklistResponse,
)
from modules.tenant.use_cases.manage_tenant import (
    create_tenant, list_tenants, get_tenant,
    create_lease, list_leases,
    create_check_in_out,
    create_vote_topic, list_vote_topics, cast_vote,
    add_to_blacklist, remove_from_blacklist, list_blacklist,
)

router = APIRouter()


# ===== 租客 =====

@router.post("/tenants", response_model=TenantResponse, status_code=201)
async def api_create_tenant(
    data: TenantCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await create_tenant(db, data)


@router.get("/tenants", response_model=TenantListResponse)
async def api_list_tenants(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await list_tenants(db, page=page, size=size)


@router.get("/tenants/{tenant_id}", response_model=TenantResponse)
async def api_get_tenant(
    tenant_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await get_tenant(db, tenant_id)


# ===== 租约 =====

@router.post("/leases", response_model=LeaseResponse, status_code=201)
async def api_create_lease(
    data: LeaseCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await create_lease(db, data)


@router.get("/leases", response_model=LeaseListResponse)
async def api_list_leases(
    status: str | None = None,
    property_id: str | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await list_leases(db, status_filter=status, property_id=property_id, page=page, size=size)


# ===== 入退住 =====

@router.post("/check-in-out", response_model=CheckInOutResponse, status_code=201)
async def api_check_in_out(
    data: CheckInOutCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await create_check_in_out(db, data, operator_id=user["user_id"])


# ===== 投票 =====

@router.post("/votes/topics", response_model=VoteTopicResponse, status_code=201)
async def api_create_vote_topic(
    data: VoteTopicCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await create_vote_topic(db, data, creator_id=user["user_id"])


@router.get("/votes/topics", response_model=list[VoteTopicResponse])
async def api_list_vote_topics(
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await list_vote_topics(db, status_filter=status)


@router.post("/votes/cast")
async def api_cast_vote(
    data: CastVoteRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await cast_vote(db, data)


# ===== 黑名单 =====

@router.post("/blacklist", response_model=BlacklistResponse, status_code=201)
async def api_add_blacklist(
    data: BlacklistCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await add_to_blacklist(db, data, approved_by=user["user_id"])


@router.delete("/blacklist/{blacklist_id}", response_model=BlacklistResponse)
async def api_remove_blacklist(
    blacklist_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await remove_from_blacklist(db, blacklist_id, removed_by=user["user_id"])


@router.get("/blacklist", response_model=list[BlacklistResponse])
async def api_list_blacklist(
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await list_blacklist(db, status_filter=status)
