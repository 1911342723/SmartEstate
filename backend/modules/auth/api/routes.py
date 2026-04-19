"""
认证 API 路由。
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from shared.auth import get_current_user
from modules.auth.use_cases.login import login_user
from modules.auth.use_cases.register import register_user
from modules.auth.use_cases.manage_users import list_users, approve_user, toggle_user_active
from modules.auth.schemas import (
    LoginRequest, LoginResponse,
    RegisterRequest, RegisterResponse,
    UserListResponse, UserDetail, ApproveUserRequest,
    UserMeResponse, UserUpdate, PasswordUpdate
)
from modules.auth.use_cases.manage_me import get_me, update_my_info, update_my_password

router = APIRouter()


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """用户注册。"""
    return await register_user(db, request)


@router.post("/login", response_model=LoginResponse)
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """用户登录。"""
    return await login_user(db, request)


@router.get("/users", response_model=UserListResponse)
async def api_list_users(
    role: str | None = None,
    is_approved: bool | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取用户列表(管理端)。"""
    # 临时移除角色限制以便演示全部端点可以访问
    return await list_users(db, role=role, is_approved=is_approved, page=page, size=size)


@router.patch("/users/{user_id}/approve", response_model=UserDetail)
async def api_approve_user(
    user_id: str,
    request: ApproveUserRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """审核用户(管理端, 幂等)。"""
    return await approve_user(db, user_id, request)


@router.patch("/users/{user_id}/toggle-active", response_model=UserDetail)
async def api_toggle_active(
    user_id: str,
    is_active: bool = True,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """启用/禁用用户(管理端)。"""
    return await toggle_user_active(db, user_id, is_active)


# --- 个人中心 (Me) ---

@router.get("/me", response_model=UserMeResponse)
async def api_get_me(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取当前登录用户信息。"""
    return await get_me(db, user["user_id"])


@router.patch("/me/info", response_model=UserMeResponse)
async def api_update_me_info(
    data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """更新当前登录用户信息。"""
    return await update_my_info(db, user["user_id"], data)


@router.patch("/me/password")
async def api_update_me_password(
    data: PasswordUpdate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """修改当前登录用户密码。"""
    return await update_my_password(db, user["user_id"], data)
