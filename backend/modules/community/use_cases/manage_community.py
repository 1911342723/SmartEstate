"""
小区管理用例。
"""

from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from modules.community.domain.models import Community
from modules.community.schemas import CommunityCreate, CommunityUpdate


async def create_community(db: AsyncSession, data: CommunityCreate) -> Community:
    """创建小区。"""
    community = Community(**data.model_dump())
    db.add(community)
    await db.flush()
    await db.refresh(community)
    return community


async def list_communities(
    db: AsyncSession, *, page: int = 1, size: int = 20, is_active: bool | None = None,
):
    """小区列表(分页)。"""
    query = select(Community)
    count_query = select(func.count()).select_from(Community)

    if is_active is not None:
        query = query.where(Community.is_active == is_active)
        count_query = count_query.where(Community.is_active == is_active)

    total = await db.scalar(count_query)
    result = await db.execute(
        query.order_by(Community.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
    )
    items = result.scalars().all()
    return {"items": items, "total": total or 0}


async def get_community(db: AsyncSession, community_id: str) -> Community:
    """获取小区详情。"""
    community = await db.get(Community, community_id)
    if not community:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="小区不存在")
    return community


async def update_community(db: AsyncSession, community_id: str, data: CommunityUpdate) -> Community:
    """更新小区信息。"""
    community = await get_community(db, community_id)
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(community, key, value)
    await db.flush()
    await db.refresh(community)
    return community
