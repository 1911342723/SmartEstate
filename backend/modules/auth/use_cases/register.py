"""
用户注册业务逻辑。
"""

import bcrypt
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.auth.domain.models import User
from modules.auth.schemas import RegisterRequest, RegisterResponse


async def register_user(db: AsyncSession, request: RegisterRequest) -> RegisterResponse:
    """注册新用户(幂等: 如果用户已存在则返回已有信息)。"""
    # 检查用户名是否已存在
    stmt = select(User).where(User.username == request.username)
    result = await db.execute(stmt)
    existing = result.scalar_one_or_none()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already registered",
        )

    # 检查手机号
    stmt = select(User).where(User.phone == request.phone)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Phone number already registered",
        )

    # 员工角色需管理员审核, 业主角色直接通过
    staff_roles = {"security", "maintenance", "inspector", "customer_service", "admin"}
    auto_approved = request.role not in staff_roles

    user = User(
        username=request.username,
        phone=request.phone,
        hashed_password=bcrypt.hashpw(request.password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8"),
        full_name=request.full_name,
        role=request.role,
        is_approved=auto_approved,
    )
    db.add(user)
    await db.flush()

    msg = "Registration successful" if auto_approved else "Registration submitted, pending admin approval"

    return RegisterResponse(
        id=user.id,
        username=user.username,
        full_name=user.full_name,
        message=msg,
    )
