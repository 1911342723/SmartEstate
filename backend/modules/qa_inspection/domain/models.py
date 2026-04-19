"""
质量巡检领域模型。
"""

from datetime import datetime

from sqlalchemy import String, Integer, Float, Text, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from geoalchemy2 import Geometry

from infrastructure.database import Base
from shared.utils import generate_uuid, utc_now


class InspectionTask(Base):
    """巡检任务表(由 Celery 定时下发)。"""

    __tablename__ = "inspection_tasks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    task_type: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # 指定巡检点位
    target_location: Mapped[str] = mapped_column(Geometry("POINT", srid=4326), nullable=False)
    location_name: Mapped[str] = mapped_column(String(128), nullable=False)
    # 允许偏差半径(米)
    allowed_radius: Mapped[float] = mapped_column(Float, default=50.0)

    # 指派信息
    worker_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    scheduled_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)

    # 状态
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending", index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class QAInspection(Base):
    """质量巡检记录表。"""

    __tablename__ = "qa_inspections"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    task_id: Mapped[str] = mapped_column(String(36), ForeignKey("inspection_tasks.id"), nullable=False, index=True)
    worker_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)

    # 打卡位置(用于防作弊 GPS 校验)
    location_geom: Mapped[str] = mapped_column(Geometry("POINT", srid=4326), nullable=False)
    # 与目标位置的距离(米)
    distance_to_target: Mapped[float | None] = mapped_column(Float, nullable=True)
    # 位置校验是否通过
    location_verified: Mapped[bool] = mapped_column(Boolean, default=False)

    # 上传的图片
    image_url: Mapped[str] = mapped_column(Text, nullable=False)
    image_exif: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # AI 评分
    ai_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ai_evaluation_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_deduction_reasons: Mapped[list | None] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
