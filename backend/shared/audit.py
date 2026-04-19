"""
审计日志工具。
记录所有关键操作(增删改)到 audit_logs 表，支持脱敏存储。
"""

import json
import re
from datetime import datetime

from sqlalchemy import String, Text, DateTime, JSON
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.database import Base
from shared.utils import generate_uuid, utc_now


# ---------- 脱敏规则 ----------

_SENSITIVE_FIELDS = {"id_card", "password", "hashed_password", "secret_key", "api_key"}


def _mask_value(key: str, value) -> str:
    """对敏感字段进行脱敏。"""
    if key in _SENSITIVE_FIELDS and isinstance(value, str) and len(value) > 4:
        return value[:2] + "****" + value[-2:]
    return value


def _sanitize_data(data: dict | None) -> dict | None:
    if not data:
        return data
    return {k: _mask_value(k, v) for k, v in data.items()}


# ---------- 模型 ----------

class AuditLog(Base):
    """全局操作审计日志表。"""

    __tablename__ = "audit_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    # 操作人
    operator_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    operator_role: Mapped[str | None] = mapped_column(String(20), nullable=True)
    # 操作信息
    module: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    action: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    resource_type: Mapped[str] = mapped_column(String(64), nullable=False)
    resource_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    # 变更详情(脱敏后)
    detail: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    # IP / UA
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


# ---------- 写入工具 ----------

async def log_audit(
    db: AsyncSession,
    *,
    operator_id: str,
    operator_role: str | None = None,
    module: str,
    action: str,
    resource_type: str,
    resource_id: str | None = None,
    detail: dict | None = None,
    ip_address: str | None = None,
) -> None:
    """写入一条审计日志(脱敏后存储)。"""
    entry = AuditLog(
        operator_id=operator_id,
        operator_role=operator_role,
        module=module,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        detail=_sanitize_data(detail),
        ip_address=ip_address,
    )
    db.add(entry)
    # 不单独 commit，跟随业务事务一起提交
