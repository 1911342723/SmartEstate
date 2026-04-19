"""
票据(Invoice)模型追加。
"""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import String, DateTime, ForeignKey, Numeric, Text
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.database import Base
from shared.utils import generate_uuid, generate_order_number, utc_now


class Invoice(Base):
    """电子票据表(发票/收据)。"""

    __tablename__ = "invoices"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    invoice_number: Mapped[str] = mapped_column(
        String(32), unique=True, nullable=False, index=True,
        default=lambda: generate_order_number("INV"),
    )
    # 关联
    bill_id: Mapped[str] = mapped_column(String(36), ForeignKey("bills.id"), nullable=False, index=True)
    owner_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("owners.id"), nullable=True)

    # 票据类型: receipt(收据), invoice(发票)
    invoice_type: Mapped[str] = mapped_column(String(16), nullable=False, default="receipt")
    # 金额
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    # 税务信息(发票时)
    tax_number: Mapped[str | None] = mapped_column(String(64), nullable=True)
    tax_info: Mapped[str | None] = mapped_column(Text, nullable=True)
    # PDF 下载链接
    pdf_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    # 状态: generated, voided
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="generated")

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
