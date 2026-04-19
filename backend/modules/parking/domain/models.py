"""
停车管理领域模型。
包含: 车位、停车记录、挪车申请。
"""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import String, Integer, Float, Text, DateTime, ForeignKey, JSON, Numeric, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.database import Base
from shared.utils import generate_uuid, deterministic_hash, utc_now


def _generate_parking_id(building: str, floor: str, number: str) -> str:
    """使用 MD5 哈希生成车位 ID(禁止用 hash())。"""
    return deterministic_hash(f"parking:{building}:{floor}:{number}")


class ParkingSpace(Base):
    """车位表。"""

    __tablename__ = "parking_spaces"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    community_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("communities.id"), nullable=True, index=True)
    # 车位编号
    space_number: Mapped[str] = mapped_column(String(32), nullable=False, unique=True, index=True)
    # 位置
    area: Mapped[str | None] = mapped_column(String(64), nullable=True)  # 区域(A区/B区)
    floor: Mapped[str | None] = mapped_column(String(16), nullable=True)  # 楼层(B1/B2)
    # 类型: fixed(固定), temporary(临时), shared(共享), monthly(月租)
    space_type: Mapped[str] = mapped_column(String(16), nullable=False, default="fixed", index=True)
    # 关联业主(固定车位)
    owner_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("owners.id"), nullable=True, index=True)
    # 车牌
    plate_number: Mapped[str | None] = mapped_column(String(20), nullable=True, index=True)
    # 状态: available, occupied, reserved, maintenance
    status: Mapped[str] = mapped_column(String(16), default="available", index=True)
    # 月租价格
    monthly_fee: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)


class ParkingRecord(Base):
    """停车记录表。"""

    __tablename__ = "parking_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    space_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("parking_spaces.id"), nullable=True, index=True)
    plate_number: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    # 进出时间
    enter_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    exit_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # 计费
    parking_fee: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    is_paid: Mapped[bool] = mapped_column(Boolean, default=False)
    # 类型: temporary, monthly
    parking_type: Mapped[str] = mapped_column(String(16), nullable=False, default="temporary")

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class MoveCarRequest(Base):
    """挪车申请表。"""

    __tablename__ = "move_car_requests"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    # 申请人
    requester_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    # 被请求挪车的车牌
    target_plate: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    reason: Mapped[str | None] = mapped_column(String(256), nullable=True)
    # 状态: pending, notified, resolved
    status: Mapped[str] = mapped_column(String(16), default="pending", index=True)
    # 通知是否发送
    notification_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    # 幂等
    idempotency_key: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
