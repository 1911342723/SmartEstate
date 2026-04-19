"""
工单流转领域模型。
"""

from datetime import datetime

from sqlalchemy import String, Integer, Float, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2 import Geometry

from infrastructure.database import Base
from shared.utils import generate_uuid, generate_order_number, utc_now


class WorkOrder(Base):
    """工单表。"""

    __tablename__ = "work_orders"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    order_number: Mapped[str] = mapped_column(
        String(32), unique=True, nullable=False, index=True,
        default=lambda: generate_order_number("WO"),
    )

    # 报修信息
    title: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    fault_category: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    severity: Mapped[str] = mapped_column(String(16), nullable=False, default="moderate")
    priority: Mapped[str] = mapped_column(String(16), nullable=False, default="medium")

    # 图片(多模态报修)
    image_urls: Mapped[list | None] = mapped_column(JSON, nullable=True)

    # AI 分析结果
    ai_diagnosis: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    required_tools: Mapped[list | None] = mapped_column(JSON, nullable=True)

    # 关联人
    reporter_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    assignee_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    property_id: Mapped[str] = mapped_column(String(36), ForeignKey("properties.id"), nullable=False, index=True)

    # 位置(用于就近派单)
    location: Mapped[str | None] = mapped_column(Geometry("POINT", srid=4326), nullable=True)

    # 状态流转
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending", index=True)
    assigned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    # 评价
    rating: Mapped[int | None] = mapped_column(Integer, nullable=True)
    review_comment: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    @property
    def latitude(self) -> float | None:
        return None

    @property
    def longitude(self) -> float | None:
        return None


class WorkOrderLog(Base):
    """工单操作日志表。"""

    __tablename__ = "work_order_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    work_order_id: Mapped[str] = mapped_column(String(36), ForeignKey("work_orders.id"), nullable=False, index=True)
    operator_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    action: Mapped[str] = mapped_column(String(32), nullable=False)
    from_status: Mapped[str | None] = mapped_column(String(20), nullable=True)
    to_status: Mapped[str] = mapped_column(String(20), nullable=False)
    remark: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
