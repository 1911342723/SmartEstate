"""
权限中间件。
通过依赖注入工厂实现角色级权限控制，替代路由中硬编码的 if role != "admin"。
"""

from fastapi import Depends, HTTPException, status

from shared.auth import get_current_user


def require_roles(*allowed_roles: str):
    """
    角色权限校验依赖注入工厂。

    用法:
        @router.get("/admin-only", dependencies=[Depends(require_roles("admin"))])
        或
        user: dict = Depends(require_roles("admin", "manager"))
    """
    async def _check_role(user: dict = Depends(get_current_user)) -> dict:
        user_role = user.get("role", "")
        if user_role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"权限不足，需要角色: {', '.join(allowed_roles)}",
            )
        return user
    return _check_role


def require_admin():
    """快捷方式: 仅超级管理员可访问。"""
    return require_roles("admin")


def require_management():
    """快捷方式: 管理层（管理员 + 经理）可访问。"""
    return require_roles("admin", "manager")


def require_staff():
    """快捷方式: 所有内部人员（管理员 + 经理 + 员工 + 维修工）可访问。"""
    return require_roles("admin", "manager", "staff", "maintenance")
