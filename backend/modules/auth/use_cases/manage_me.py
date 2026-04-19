"""
当前用户个人中心用例。
"""

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from passlib.context import CryptContext

from modules.auth.domain.models import User
from modules.auth.schemas import UserUpdate, PasswordUpdate

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def get_me(db: AsyncSession, user_id: str) -> User:
    """获取当前用户详情。"""
    stmt = select(User).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    return user


async def update_my_info(db: AsyncSession, user_id: str, data: UserUpdate) -> User:
    """更新当前用户信息。"""
    user = await get_me(db, user_id)
    
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)
        
    await db.commit()
    await db.refresh(user)
    return user


async def update_my_password(db: AsyncSession, user_id: str, data: PasswordUpdate) -> dict:
    """更新当前用户密码。"""
    user = await get_me(db, user_id)
    
    # 验证原密码
    if not pwd_context.verify(data.old_password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="原密码错误",
        )
        
    # 验证新密码强度
    if len(data.new_password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="新密码长度不能少于6位",
        )
        
    # 设置新密码
    user.hashed_password = pwd_context.hash(data.new_password)
    await db.commit()
    
    return {"message": "密码修改成功"}
