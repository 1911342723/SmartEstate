"""
用户登录业务逻辑。
"""

import bcrypt
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.auth.domain.models import User
from modules.auth.schemas import LoginRequest, LoginResponse
from shared.auth import create_access_token


async def login_user(db: AsyncSession, request: LoginRequest) -> LoginResponse:
    """用户登录, 返回 JWT Token。支持用户名或手机号登录。"""
    # 先按用户名查询
    stmt = select(User).where(User.username == request.username)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    # 未找到则按手机号查询
    if not user:
        stmt = select(User).where(User.phone == request.username)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()

    if not user or not bcrypt.checkpw(
        request.password.encode("utf-8"),
        user.hashed_password.encode("utf-8"),
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled",
        )

    if not user.is_approved:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account pending approval",
        )

    token = create_access_token(data={"sub": user.id, "role": user.role})

    return LoginResponse(
        access_token=token,
        user_id=user.id,
        username=user.username,
        role=user.role,
    )
