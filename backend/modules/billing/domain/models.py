"""
收费管理领域模型。
包含: 收费项目、计费规则、滞纳金规则、账单、支付记录、预存账户。
"""

from datetime import datetime, date
from decimal import Decimal

from sqlalchemy import String, Integer, Float, Text, DateTime, Date, ForeignKey, JSON, Numeric, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.database import Base
from shared.utils import generate_uuid, generate_order_number, utc_now


class ChargeItem(Base):
    """收费项目表(物业费/公摊水电费/停车费/装修押金等)。"""

    __tablename__ = "charge_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    community_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("communities.id"), nullable=True, index=True)
    # 项目信息
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(32), nullable=False, index=True)  # property_fee, utility, parking, deposit, other
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    # 是否启用
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    # 关系
    rules: Mapped[list["ChargingRule"]] = relationship(back_populates="charge_item")


class ChargingRule(Base):
    """计费规则表(结构化 JSON 存储, 禁止硬编码)。"""

    __tablename__ = "charging_rules"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    charge_item_id: Mapped[str] = mapped_column(String(36), ForeignKey("charge_items.id"), nullable=False, index=True)

    # 计费方式: by_area(按面积), by_unit(按户), by_meter(按仪表), fixed(固定)
    billing_method: Mapped[str] = mapped_column(String(20), nullable=False)
    # 单价
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 4), nullable=False)
    # 计费周期: monthly, quarterly, yearly, one_time
    billing_cycle: Mapped[str] = mapped_column(String(16), nullable=False, default="monthly")
    # 扩展规则(JSON), 如阶梯计费、时间段计费
    rule_config: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    # 生效时间
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[date | None] = mapped_column(Date, nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    # 关系
    charge_item: Mapped["ChargeItem"] = relationship(back_populates="rules")


class LateFeeRule(Base):
    """滞纳金规则表。"""

    __tablename__ = "late_fee_rules"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    community_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("communities.id"), nullable=True, index=True)

    # 规则名称
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    # 计算方式: daily(按日), monthly(按月)
    calculation_method: Mapped[str] = mapped_column(String(16), nullable=False, default="daily")
    # 滞纳金比例(如 0.001 表示 0.1%/天)
    rate: Mapped[Decimal] = mapped_column(Numeric(8, 6), nullable=False)
    # 最高比例上限(如 0.1 表示最高 10%)
    max_rate: Mapped[Decimal | None] = mapped_column(Numeric(8, 4), nullable=True)
    # 免收天数(逾期多少天开始计收)
    grace_days: Mapped[int] = mapped_column(Integer, default=0)
    # 豁免条件(JSON), 如老人减免、低保户减免
    exemption_rules: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class Bill(Base):
    """账单表。"""

    __tablename__ = "bills"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    bill_number: Mapped[str] = mapped_column(
        String(32), unique=True, nullable=False, index=True,
        default=lambda: generate_order_number("BL"),
    )
    community_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("communities.id"), nullable=True, index=True)
    property_id: Mapped[str] = mapped_column(String(36), ForeignKey("properties.id"), nullable=False, index=True)
    owner_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("owners.id"), nullable=True, index=True)

    # 账单周期
    billing_period_start: Mapped[date] = mapped_column(Date, nullable=False)
    billing_period_end: Mapped[date] = mapped_column(Date, nullable=False)

    # 金额
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    paid_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    late_fee: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0.00"))

    # 状态: pending, partial_paid, paid, overdue, void
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending", index=True)
    # 到期日
    due_date: Mapped[date] = mapped_column(Date, nullable=False)

    # 幂等键(防止重复生成)
    idempotency_key: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)

    # 关系
    items: Mapped[list["BillItem"]] = relationship(back_populates="bill")


class BillItem(Base):
    """账单明细行。"""

    __tablename__ = "bill_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    bill_id: Mapped[str] = mapped_column(String(36), ForeignKey("bills.id"), nullable=False, index=True)
    charge_item_id: Mapped[str] = mapped_column(String(36), ForeignKey("charge_items.id"), nullable=False)

    # 计费信息
    item_name: Mapped[str] = mapped_column(String(64), nullable=False)
    quantity: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False, default=Decimal("1"))
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 4), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    remark: Mapped[str | None] = mapped_column(String(256), nullable=True)

    # 关系
    bill: Mapped["Bill"] = relationship(back_populates="items")


class Payment(Base):
    """支付记录表。"""

    __tablename__ = "payments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    payment_number: Mapped[str] = mapped_column(
        String(32), unique=True, nullable=False, index=True,
        default=lambda: generate_order_number("PY"),
    )
    bill_id: Mapped[str] = mapped_column(String(36), ForeignKey("bills.id"), nullable=False, index=True)
    # 支付方式: wechat, alipay, bank_card, cash, prepaid
    payment_method: Mapped[str] = mapped_column(String(20), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    # 状态: pending, success, failed, refunded
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="pending", index=True)
    # 第三方交易号
    transaction_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    # 凭证
    receipt_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    # 操作人
    operator_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    remark: Mapped[str | None] = mapped_column(String(256), nullable=True)

    # 幂等(支付回调)
    idempotency_key: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class PrepaidAccount(Base):
    """预存账户表。"""

    __tablename__ = "prepaid_accounts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    owner_id: Mapped[str] = mapped_column(String(36), ForeignKey("owners.id"), unique=True, nullable=False, index=True)
    # 余额
    balance: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)


class PrepaidTransaction(Base):
    """预存账户交易流水。"""

    __tablename__ = "prepaid_transactions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    account_id: Mapped[str] = mapped_column(String(36), ForeignKey("prepaid_accounts.id"), nullable=False, index=True)
    # 交易类型: deposit(充值), deduction(抵扣), refund(退款)
    transaction_type: Mapped[str] = mapped_column(String(16), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    # 关联账单(抵扣时)
    bill_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("bills.id"), nullable=True)
    remark: Mapped[str | None] = mapped_column(String(256), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
