"""
财务流水管理(复式记账, 哈希链)。
"""

from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from modules.financial.domain.models import FinancialLedger
from modules.financial.schemas import (
    LedgerEntryCreate, LedgerEntryResponse, LedgerListResponse,
)
from shared.utils import generate_order_number, generate_hash_chain


GENESIS_HASH = "0" * 64


async def create_ledger_entry(
    db: AsyncSession,
    data: LedgerEntryCreate,
    operator_id: str,
) -> LedgerEntryResponse:
    """创建财务流水条目(含哈希链)。"""
    # 获取最新序号和哈希
    stmt = select(FinancialLedger).order_by(FinancialLedger.sequence.desc()).limit(1)
    result = await db.execute(stmt)
    last_entry = result.scalar_one_or_none()

    new_sequence = (last_entry.sequence + 1) if last_entry else 1
    previous_hash = last_entry.hash_value if last_entry else GENESIS_HASH

    # 构建记账数据字符串(用于哈希)
    entry_data = (
        f"{new_sequence}|{data.transaction_date.isoformat()}"
        f"|{data.debit_account}|{data.credit_account}"
        f"|{data.amount}|{data.description}"
    )
    hash_value = generate_hash_chain(previous_hash, entry_data)

    entry = FinancialLedger(
        entry_number=generate_order_number("FN"),
        sequence=new_sequence,
        transaction_date=data.transaction_date,
        debit_account=data.debit_account,
        credit_account=data.credit_account,
        amount=data.amount,
        building=data.building,
        description=data.description,
        category=data.category,
        receipt_urls=data.receipt_urls,
        previous_hash=previous_hash,
        hash_value=hash_value,
        operator_id=operator_id,
    )
    db.add(entry)
    await db.flush()
    return LedgerEntryResponse.model_validate(entry)


async def list_ledger_entries(
    db: AsyncSession,
    category: str | None = None,
    building: str | None = None,
    page: int = 1,
    size: int = 20,
) -> LedgerListResponse:
    """分页查询财务流水。"""
    base_query = select(FinancialLedger)
    count_query = select(func.count(FinancialLedger.id))

    if category:
        base_query = base_query.where(FinancialLedger.category == category)
        count_query = count_query.where(FinancialLedger.category == category)
    if building:
        base_query = base_query.where(FinancialLedger.building == building)
        count_query = count_query.where(FinancialLedger.building == building)

    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    stmt = base_query.offset((page - 1) * size).limit(size).order_by(FinancialLedger.sequence.desc())
    result = await db.execute(stmt)
    items = [LedgerEntryResponse.model_validate(e) for e in result.scalars().all()]

    return LedgerListResponse(items=items, total=total)
