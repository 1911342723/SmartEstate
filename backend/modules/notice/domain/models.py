"""
通知/公告领域模型。
"""

from datetime import datetime

from sqlalchemy import String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.database import Base
from shared.utils import generate_uuid, utc_now


class Notice(Base):
    """公告通知表。"""

    __tablename__ = "notices"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    community_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("communities.id"), nullable=True, index=True)
    # 公告信息
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    # 类型: announcement(公告), maintenance(停水停电), emergency(紧急), activity(活动)
    notice_type: Mapped[str] = mapped_column(String(20), nullable=False, default="announcement", index=True)
    # 优先级: low, normal, high, urgent
    priority: Mapped[str] = mapped_column(String(16), nullable=False, default="normal")
    # 发布信息
    publish_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expire_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    # 状态: draft, published, withdrawn
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="draft", index=True)
    # 创建人
    creator_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)


class NoticeReadLog(Base):
    """公告已读记录表。"""

    __tablename__ = "notice_read_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    notice_id: Mapped[str] = mapped_column(String(36), ForeignKey("notices.id"), nullable=False, index=True)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)

    read_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
