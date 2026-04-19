"""
通知模块用例。
"""

from datetime import datetime, timezone

from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession

from modules.notice.domain.models import Notice, NoticeReadLog
from modules.notice.schemas import NoticeCreate, NoticeUpdate
from shared.utils import utc_now


async def create_notice(
    db: AsyncSession, data: NoticeCreate, creator_id: str
) -> Notice:
    """创建公告。"""
    notice = Notice(
        community_id=data.community_id,
        title=data.title,
        content=data.content,
        notice_type=data.notice_type,
        priority=data.priority,
        publish_time=data.publish_time,
        expire_time=data.expire_time,
        creator_id=creator_id,
    )
    # 如果设置了发布时间且已过，则直接发布
    if data.publish_time and data.publish_time <= datetime.now(timezone.utc):
        notice.status = "published"
    db.add(notice)
    await db.commit()
    await db.refresh(notice)
    return notice


async def list_notices(
    db: AsyncSession,
    *,
    notice_type: str | None = None,
    community_id: str | None = None,
    status: str | None = None,
    page: int = 1,
    size: int = 20,
) -> dict:
    """公告列表。"""
    query = select(Notice)
    count_query = select(func.count(Notice.id))

    if notice_type:
        query = query.where(Notice.notice_type == notice_type)
        count_query = count_query.where(Notice.notice_type == notice_type)
    if community_id:
        query = query.where(Notice.community_id == community_id)
        count_query = count_query.where(Notice.community_id == community_id)
    if status:
        query = query.where(Notice.status == status)
        count_query = count_query.where(Notice.status == status)

    total = (await db.execute(count_query)).scalar() or 0
    query = query.order_by(Notice.created_at.desc()).offset((page - 1) * size).limit(size)
    result = await db.execute(query)
    items = result.scalars().all()

    return {"items": items, "total": total, "page": page, "size": size}


async def get_notice(db: AsyncSession, notice_id: str) -> Notice | None:
    """获取公告详情。"""
    result = await db.execute(select(Notice).where(Notice.id == notice_id))
    return result.scalar_one_or_none()


async def update_notice(
    db: AsyncSession, notice_id: str, data: NoticeUpdate
) -> Notice | None:
    """更新公告。"""
    notice = await get_notice(db, notice_id)
    if not notice:
        return None
    update_data = data.model_dump(exclude_unset=True)
    for key, val in update_data.items():
        setattr(notice, key, val)
    await db.commit()
    await db.refresh(notice)
    return notice


async def publish_notice(db: AsyncSession, notice_id: str) -> Notice | None:
    """发布公告。"""
    notice = await get_notice(db, notice_id)
    if not notice:
        return None
    notice.status = "published"
    notice.publish_time = utc_now()
    await db.commit()
    await db.refresh(notice)
    return notice


async def withdraw_notice(db: AsyncSession, notice_id: str) -> Notice | None:
    """撤回公告。"""
    notice = await get_notice(db, notice_id)
    if not notice:
        return None
    notice.status = "withdrawn"
    await db.commit()
    await db.refresh(notice)
    return notice


async def mark_as_read(
    db: AsyncSession, notice_id: str, user_id: str
) -> None:
    """标记公告为已读(幂等)。"""
    existing = await db.execute(
        select(NoticeReadLog).where(
            NoticeReadLog.notice_id == notice_id,
            NoticeReadLog.user_id == user_id,
        )
    )
    if existing.scalar_one_or_none():
        return  # 已读，幂等返回

    log = NoticeReadLog(notice_id=notice_id, user_id=user_id)
    db.add(log)
    await db.commit()


async def get_unread_count(
    db: AsyncSession, user_id: str, community_id: str | None = None
) -> int:
    """获取未读公告数量。"""
    subquery = select(NoticeReadLog.notice_id).where(
        NoticeReadLog.user_id == user_id
    ).scalar_subquery()

    query = select(func.count(Notice.id)).where(
        Notice.status == "published",
        Notice.id.not_in(subquery),
    )
    if community_id:
        query = query.where(Notice.community_id == community_id)

    result = await db.execute(query)
    return result.scalar() or 0
