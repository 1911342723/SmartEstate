"""
认证相关 Pydantic Schema。
"""

from datetime import datetime
from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    phone: str = Field(..., pattern=r"^1[3-9]\d{9}$")
    password: str = Field(..., min_length=6, max_length=128)
    full_name: str = Field(..., min_length=1, max_length=64)
    role: str = Field(default="owner")


class RegisterResponse(BaseModel):
    id: str
    username: str
    full_name: str
    message: str = "Registration successful"


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    username: str
    role: str


class UserDetail(BaseModel):
    """用户详情(管理端)。"""
    id: str
    username: str
    phone: str
    full_name: str
    role: str
    is_active: bool
    is_approved: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class UserListResponse(BaseModel):
    """用户列表响应(管理端)。"""
    items: list[UserDetail]
    total: int


class ApproveUserRequest(BaseModel):
    """审核用户请求。"""
    is_approved: bool


class UserMeResponse(BaseModel):
    """当前用户信息响应。"""
    id: str
    username: str
    phone: str
    full_name: str
    role: str
    avatar_url: str | None = None

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    """更新当前用户信息请求。"""
    full_name: str | None = None
    avatar_url: str | None = None


class PasswordUpdate(BaseModel):
    """更新密码请求。"""
    old_password: str
    new_password: str
