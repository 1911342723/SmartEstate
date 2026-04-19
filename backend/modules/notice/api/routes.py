"""
通知模块 API 路由。
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from shared.auth import get_current_user
from modules.notice.schemas import (
    NoticeCreate, NoticeUpdate, NoticeResponse,
    NoticeListResponse, UnreadCountResponse,
)
from modules.notice.use_cases.manage_notice import (
    create_notice, list_notices, get_notice, update_notice,
    publish_notice, withdraw_notice, mark_as_read, get_unread_count,
)

router = APIRouter()


@router.post("", response_model=NoticeResponse, status_code=201)
async def api_create_notice(
    data: NoticeCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """创建公告。"""
    return await create_notice(db, data, creator_id=user["user_id"])


@router.get("", response_model=NoticeListResponse)
async def api_list_notices(
    notice_type: str | None = None,
    community_id: str | None = None,
    status: str | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """公告列表。"""
    return await list_notices(
        db, notice_type=notice_type, community_id=community_id,
        status=status, page=page, size=size,
    )


@router.get("/unread-count", response_model=UnreadCountResponse)
async def api_unread_count(
    community_id: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取未读公告数量。"""
    count = await get_unread_count(db, user["user_id"], community_id)
    return {"count": count}


@router.get("/{notice_id}", response_model=NoticeResponse)
async def api_get_notice(
    notice_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取公告详情。"""
    notice = await get_notice(db, notice_id)
    if not notice:
        raise HTTPException(status_code=404, detail="公告不存在")
    return notice


@router.patch("/{notice_id}", response_model=NoticeResponse)
async def api_update_notice(
    notice_id: str,
    data: NoticeUpdate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """更新公告。"""
    notice = await update_notice(db, notice_id, data)
    if not notice:
        raise HTTPException(status_code=404, detail="公告不存在")
    return notice


@router.post("/{notice_id}/publish", response_model=NoticeResponse)
async def api_publish_notice(
    notice_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """发布公告。"""
    notice = await publish_notice(db, notice_id)
    if not notice:
        raise HTTPException(status_code=404, detail="公告不存在")
    return notice


@router.post("/{notice_id}/withdraw", response_model=NoticeResponse)
async def api_withdraw_notice(
    notice_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """撤回公告。"""
    notice = await withdraw_notice(db, notice_id)
    if not notice:
        raise HTTPException(status_code=404, detail="公告不存在")
    return notice


@router.post("/{notice_id}/read", status_code=204)
async def api_mark_as_read(
    notice_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """标记公告为已读(幂等)。"""
    await mark_as_read(db, notice_id, user["user_id"])
