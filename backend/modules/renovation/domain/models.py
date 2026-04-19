"""
装修申请领域模型。
"""

from datetime import datetime, date

from sqlalchemy import String, Text, DateTime, Date, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.database import Base
from shared.utils import generate_uuid, utc_now


class RenovationApplication(Base):
    """装修申请表。"""

    __tablename__ = "renovation_applications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    application_number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)

    # 关联
    property_id: Mapped[str] = mapped_column(String(36), ForeignKey("properties.id"), nullable=False, index=True)
    applicant_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)

    # 装修信息
    renovation_company: Mapped[str | None] = mapped_column(String(128), nullable=True)
    renovation_description: Mapped[str] = mapped_column(Text, nullable=False)

    # 施工周期
    planned_start_date: Mapped[date] = mapped_column(Date, nullable=False)
    planned_end_date: Mapped[date] = mapped_column(Date, nullable=False)

    # 图纸
    blueprint_urls: Mapped[list | None] = mapped_column(JSON, nullable=True)

    # AI 审核
    review_status: Mapped[str] = mapped_column(String(20), nullable=False, default="submitted", index=True)
    ai_compliance_report: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    ai_risk_highlights: Mapped[list | None] = mapped_column(JSON, nullable=True)

    # 人工审核
    reviewer_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    reviewer_comment: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)


class RenovationMonitorAlert(Base):
    """装修施工期 CV 监控预警表(幂等: 同时间段同类型不重复)。"""

    __tablename__ = "renovation_monitor_alerts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    application_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("renovation_applications.id"), nullable=False, index=True,
    )

    # 预警信息
    alert_type: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    camera_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    snapshot_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    confidence_score: Mapped[float | None] = mapped_column(nullable=True)

    # 幂等键: 使用 MD5(application_id + alert_type + time_window) 确保不重复创建
    idempotency_key: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)

    # 处理状态
    is_resolved: Mapped[bool] = mapped_column(default=False)
    resolved_by: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
