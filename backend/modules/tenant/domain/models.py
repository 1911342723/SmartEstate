"""
租客与住户管理领域模型。
包含: 租客信息、租约、入退住记录、业主投票、业主黑名单。
"""

from datetime import datetime, date
from decimal import Decimal

from sqlalchemy import String, Integer, Float, Text, DateTime, Date, ForeignKey, JSON, Numeric, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.database import Base
from shared.utils import generate_uuid, utc_now


class Tenant(Base):
    """租客信息表。"""

    __tablename__ = "tenants"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    # 关联用户(可选)
    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    id_card: Mapped[str | None] = mapped_column(String(18), nullable=True)
    # 紧急联系人
    emergency_contact: Mapped[str | None] = mapped_column(String(64), nullable=True)
    emergency_phone: Mapped[str | None] = mapped_column(String(20), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class LeaseContract(Base):
    """租约表。"""

    __tablename__ = "lease_contracts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    tenant_id: Mapped[str] = mapped_column(String(36), ForeignKey("tenants.id"), nullable=False, index=True)
    property_id: Mapped[str] = mapped_column(String(36), ForeignKey("properties.id"), nullable=False, index=True)
    owner_id: Mapped[str] = mapped_column(String(36), ForeignKey("owners.id"), nullable=False, index=True)

    # 租期
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    # 租金
    monthly_rent: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    deposit: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    # 付款状态: normal, overdue, terminated
    payment_status: Mapped[str] = mapped_column(String(20), default="normal", index=True)
    # 状态: active, expired, terminated
    status: Mapped[str] = mapped_column(String(20), default="active", index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)


class CheckInOutRecord(Base):
    """入住/退租登记表。"""

    __tablename__ = "check_in_out_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    property_id: Mapped[str] = mapped_column(String(36), ForeignKey("properties.id"), nullable=False, index=True)
    # 关联(业主或租客)
    person_type: Mapped[str] = mapped_column(String(10), nullable=False)  # owner / tenant
    person_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    # 类型: check_in / check_out
    record_type: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    record_date: Mapped[date] = mapped_column(Date, nullable=False)
    # 退租附加信息
    has_arrears: Mapped[bool] = mapped_column(Boolean, default=False)
    has_pending_repair: Mapped[bool] = mapped_column(Boolean, default=False)
    remark: Mapped[str | None] = mapped_column(Text, nullable=True)
    # 操作人
    operator_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)
    # 幂等(同人同房同天不重复)
    idempotency_key: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class VoteTopic(Base):
    """业主投票议题表。"""

    __tablename__ = "vote_topics"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    community_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("communities.id"), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    # 选项(JSON 数组)
    options: Mapped[list] = mapped_column(JSON, nullable=False)
    # 投票时间
    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    # 状态: draft, active, closed
    status: Mapped[str] = mapped_column(String(16), default="draft", index=True)
    # 创建人
    creator_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class OwnerVote(Base):
    """业主投票记录表(不可篡改)。"""

    __tablename__ = "owner_votes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    topic_id: Mapped[str] = mapped_column(String(36), ForeignKey("vote_topics.id"), nullable=False, index=True)
    owner_id: Mapped[str] = mapped_column(String(36), ForeignKey("owners.id"), nullable=False, index=True)
    property_id: Mapped[str] = mapped_column(String(36), ForeignKey("properties.id"), nullable=False)
    # 投票选项
    selected_option: Mapped[str] = mapped_column(String(64), nullable=False)
    # 面积权重
    area_weight: Mapped[float] = mapped_column(Float, nullable=False)
    # 幂等(同人同议题不重复投票)
    idempotency_key: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class OwnerBlacklist(Base):
    """业主黑名单表。"""

    __tablename__ = "owner_blacklist"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    owner_id: Mapped[str] = mapped_column(String(36), ForeignKey("owners.id"), nullable=False, index=True)
    # 原因
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    # 类型: arrears(欠费), violation(违规), other
    blacklist_type: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    # 限制项(JSON): ["access_control", "repair", "parking"]
    restrictions: Mapped[list | None] = mapped_column(JSON, nullable=True)
    # 状态: active, removed
    status: Mapped[str] = mapped_column(String(16), default="active", index=True)
    # 审批
    approved_by: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    removed_by: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    removed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
