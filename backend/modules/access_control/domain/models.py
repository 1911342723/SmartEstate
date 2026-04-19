"""
门禁管理领域模型。
包含: 门禁点位、门禁权限、开门记录、访客通行证。
"""

from datetime import datetime

from sqlalchemy import String, Text, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.database import Base
from shared.utils import generate_uuid, utc_now


class AccessPoint(Base):
    """门禁点位表。"""

    __tablename__ = "access_points"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    community_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("communities.id"), nullable=True, index=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    # 位置描述
    location_description: Mapped[str | None] = mapped_column(String(256), nullable=True)
    # 设备信息
    device_id: Mapped[str | None] = mapped_column(String(64), nullable=True, unique=True)
    device_type: Mapped[str | None] = mapped_column(String(32), nullable=True)  # face, card, qr, mixed
    # 硬件状态
    is_online: Mapped[bool] = mapped_column(Boolean, default=True)
    last_heartbeat: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # 配置
    config: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class AccessPermission(Base):
    """门禁权限表。"""

    __tablename__ = "access_permissions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    # 被授权人
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    access_point_id: Mapped[str] = mapped_column(String(36), ForeignKey("access_points.id"), nullable=False, index=True)
    # 权限类型: permanent(永久), temporary(临时)
    permission_type: Mapped[str] = mapped_column(String(16), nullable=False, default="permanent")
    # 开门方式: face, card, qr, all
    access_method: Mapped[str] = mapped_column(String(16), nullable=False, default="all")
    # 有效期
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    valid_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # 状态
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    # 幂等(同人同设备同类型不重复)
    idempotency_key: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class AccessLog(Base):
    """开门记录表。"""

    __tablename__ = "access_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    access_point_id: Mapped[str] = mapped_column(String(36), ForeignKey("access_points.id"), nullable=False, index=True)
    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    # 开门方式
    access_method: Mapped[str] = mapped_column(String(16), nullable=False)
    # 是否异常
    is_anomaly: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    anomaly_reason: Mapped[str | None] = mapped_column(String(256), nullable=True)
    # 抓拍照片
    snapshot_url: Mapped[str | None] = mapped_column(String(512), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class VisitorPass(Base):
    """访客通行证表。"""

    __tablename__ = "visitor_passes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    # 邀请人(业主)
    inviter_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    # 访客信息
    visitor_name: Mapped[str] = mapped_column(String(64), nullable=False)
    visitor_phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    # 授权门禁
    access_point_id: Mapped[str] = mapped_column(String(36), ForeignKey("access_points.id"), nullable=False)
    # 通行密码/二维码内容
    pass_code: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    # 有效期
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    valid_until: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    # 使用次数限制
    max_uses: Mapped[int | None] = mapped_column(nullable=True)
    used_count: Mapped[int] = mapped_column(default=0)
    # 状态
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
