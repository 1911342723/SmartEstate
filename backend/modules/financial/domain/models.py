"""
财务流水领域模型。
采用复式记账法, 包含哈希链校验确保不可篡改。
"""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import String, Text, DateTime, Numeric, ForeignKey, JSON, Integer
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.database import Base
from shared.utils import generate_uuid, utc_now


class FinancialLedger(Base):
    """财务流水总账(复式记账)。"""

    __tablename__ = "financial_ledgers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    entry_number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)

    # 序号(严格递增, 用于链式校验)
    sequence: Mapped[int] = mapped_column(Integer, nullable=False, unique=True, index=True)

    # 记账日期
    transaction_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # 复式记账: 借方/贷方
    debit_account: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    credit_account: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    # 所属楼栋/区域(用于公摊分析)
    building: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)

    # 摘要说明
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False, index=True)

    # 附件凭证
    receipt_urls: Mapped[list | None] = mapped_column(JSON, nullable=True)

    # 哈希链校验(不可篡改)
    # hash_value = SHA256(previous_hash + entry_data)
    previous_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    hash_value: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)

    # 操作人
    operator_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class MeterReading(Base):
    """公用水电表数据表(用于公摊分析)。"""

    __tablename__ = "meter_readings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    building: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    meter_type: Mapped[str] = mapped_column(String(16), nullable=False)
    reading_value: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    reading_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    unit: Mapped[str] = mapped_column(String(8), nullable=False, default="kWh")

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
