"""
财务报表生成用例。
"""

import logging
from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from modules.billing.domain.models import Bill, BillItem, Payment
from modules.financial.domain.models import FinancialLedger

logger = logging.getLogger(__name__)


async def generate_financial_report(
    db: AsyncSession,
    *,
    report_type: str = "monthly",
    year: int | None = None,
    month: int | None = None,
    community_id: str | None = None,
) -> dict:
    """生成财务报表。"""
    today = date.today()
    if not year:
        year = today.year
    if not month:
        month = today.month

    # 应收总额
    receivable_query = select(func.coalesce(func.sum(Bill.total_amount), 0))
    if community_id:
        receivable_query = receivable_query.where(Bill.community_id == community_id)

    total_receivable = (await db.execute(receivable_query)).scalar() or Decimal("0")

    # 实收总额
    received_query = select(func.coalesce(func.sum(Bill.paid_amount), 0))
    if community_id:
        received_query = received_query.where(Bill.community_id == community_id)
    total_received = (await db.execute(received_query)).scalar() or Decimal("0")

    # 欠费总额
    overdue_query = select(func.coalesce(func.sum(Bill.total_amount - Bill.paid_amount), 0)).where(
        Bill.status.in_(["pending", "overdue", "partial_paid"])
    )
    if community_id:
        overdue_query = overdue_query.where(Bill.community_id == community_id)
    total_overdue = (await db.execute(overdue_query)).scalar() or Decimal("0")

    # 账单数量统计
    bill_count_query = select(func.count(Bill.id))
    if community_id:
        bill_count_query = bill_count_query.where(Bill.community_id == community_id)
    total_bills = (await db.execute(bill_count_query)).scalar() or 0

    paid_count = (await db.execute(
        select(func.count(Bill.id)).where(Bill.status == "paid")
    )).scalar() or 0

    # 收费率
    collection_rate = round(float(total_received) / float(total_receivable) * 100, 2) if total_receivable > 0 else 0

    return {
        "report_type": report_type,
        "period": f"{year}-{month:02d}" if report_type == "monthly" else str(year),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "total_receivable": str(total_receivable),
            "total_received": str(total_received),
            "total_overdue": str(total_overdue),
            "collection_rate": collection_rate,
            "total_bills": total_bills,
            "paid_bills": paid_count,
        },
    }
