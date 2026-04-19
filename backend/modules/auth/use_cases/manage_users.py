"""
用户管理业务逻辑(管理端)。
"""

from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from modules.auth.domain.models import User
from modules.auth.schemas import UserDetail, UserListResponse, ApproveUserRequest


async def list_users(
    db: AsyncSession,
    role: str | None = None,
    is_approved: bool | None = None,
    page: int = 1,
    size: int = 20,
) -> UserListResponse:
    """获取用户列表(管理端, 支持角色和审核状态筛选)。"""
    base_query = select(User)

    if role:
        base_query = base_query.where(User.role == role)
    if is_approved is not None:
        base_query = base_query.where(User.is_approved == is_approved)

    # 总数
    count_query = select(func.count()).select_from(base_query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    # 分页数据
    data_query = base_query.order_by(User.created_at.desc()).offset((page - 1) * size).limit(size)
    result = await db.execute(data_query)
    users = result.scalars().all()

    return UserListResponse(
        items=[UserDetail.model_validate(u) for u in users],
        total=total,
    )


async def approve_user(
    db: AsyncSession,
    user_id: str,
    request: ApproveUserRequest,
) -> UserDetail:
    """审核/取消审核用户(幂等: 已达目标状态则直接返回)。"""
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if user.is_approved != request.is_approved:
        user.is_approved = request.is_approved
        await db.flush()

    return UserDetail.model_validate(user)


async def toggle_user_active(
    db: AsyncSession,
    user_id: str,
    is_active: bool,
) -> UserDetail:
    """启用/禁用用户。"""
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if user.is_active != is_active:
        user.is_active = is_active
        await db.flush()

    return UserDetail.model_validate(user)
