"""
小区模块 API 路由。
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from shared.auth import get_current_user
from shared.permissions import require_management
from modules.community.schemas import (
    CommunityCreate, CommunityUpdate, CommunityResponse, CommunityListResponse,
)
from modules.community.use_cases.manage_community import (
    create_community, list_communities, get_community, update_community,
)

router = APIRouter()


@router.post("", response_model=CommunityResponse, status_code=201)
async def api_create_community(
    data: CommunityCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """创建小区。"""
    return await create_community(db, data)


@router.get("", response_model=CommunityListResponse)
async def api_list_communities(
    is_active: bool | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """小区列表(分页)。"""
    return await list_communities(db, page=page, size=size, is_active=is_active)


@router.get("/{community_id}", response_model=CommunityResponse)
async def api_get_community(
    community_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取小区详情。"""
    return await get_community(db, community_id)


@router.patch("/{community_id}", response_model=CommunityResponse)
async def api_update_community(
    community_id: str,
    data: CommunityUpdate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """更新小区信息。"""
    return await update_community(db, community_id, data)
