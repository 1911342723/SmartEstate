"""
舆情监控领域模型。
"""

from datetime import datetime

from sqlalchemy import String, Float, Text, DateTime, ForeignKey, JSON, Integer
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.database import Base
from shared.utils import generate_uuid, utc_now


class SentimentLog(Base):
    """舆情监控日志表。"""

    __tablename__ = "sentiment_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)

    # 文本来源
    source: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    source_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    original_text: Mapped[str] = mapped_column(Text, nullable=False)

    # NLP 分析结果
    sentiment_score: Mapped[float] = mapped_column(Float, nullable=False, index=True)
    sentiment_level: Mapped[str] = mapped_column(String(16), nullable=False, index=True)

    # 主题聚类
    topic_cluster_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    extracted_topic: Mapped[str | None] = mapped_column(String(128), nullable=True)
    keywords: Mapped[list | None] = mapped_column(JSON, nullable=True)

    # 关联预案
    emergency_plan_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class SentimentAlert(Base):
    """舆情预警事件表。"""

    __tablename__ = "sentiment_alerts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)

    # 预警信息
    topic: Mapped[str] = mapped_column(String(128), nullable=False)
    negative_count: Mapped[int] = mapped_column(Integer, nullable=False)
    avg_sentiment_score: Mapped[float] = mapped_column(Float, nullable=False)
    time_window_minutes: Mapped[int] = mapped_column(Integer, default=60)

    # AI 响应
    ai_draft_response: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_approved: Mapped[bool | None] = mapped_column(nullable=True)
    approved_by: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)

    # 状态
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending", index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
