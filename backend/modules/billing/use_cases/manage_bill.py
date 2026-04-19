"""
账单管理用例。
包含账单生成(幂等)、查询、支付处理、预存管理。
"""

from datetime import date
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from modules.billing.domain.models import Bill, BillItem, Payment, PrepaidAccount, PrepaidTransaction
from modules.billing.schemas import BillGenerateRequest, PaymentCreate, PrepaidDepositRequest
from shared.utils import deterministic_hash, generate_order_number


# ---------- 账单生成 ----------

async def generate_bills(db: AsyncSession, request: BillGenerateRequest) -> dict:
    """
    批量生成账单(幂等: 相同 property + 周期不重复创建)。
    """
    from modules.property.domain.models import Property

    query = select(Property)
    if request.property_id:
        query = query.where(Property.id == request.property_id)

    result = await db.execute(query)
    properties = result.scalars().all()

    created_count = 0
    skipped_count = 0

    for prop in properties:
        # 幂等键 = MD5(property_id + period_start + period_end)
        idem_key = deterministic_hash(
            f"{prop.id}:{request.billing_period_start}:{request.billing_period_end}"
        )

        # 检查是否已存在
        existing = await db.scalar(
            select(Bill.id).where(Bill.idempotency_key == idem_key)
        )
        if existing:
            skipped_count += 1
            continue

        bill = Bill(
            community_id=request.community_id,
            property_id=prop.id,
            billing_period_start=request.billing_period_start,
            billing_period_end=request.billing_period_end,
            total_amount=Decimal("0.00"),
            due_date=request.due_date,
            idempotency_key=idem_key,
        )
        db.add(bill)
        created_count += 1

    await db.flush()
    return {"created": created_count, "skipped": skipped_count}


async def list_bills(
    db: AsyncSession, *,
    status_filter: str | None = None,
    property_id: str | None = None,
    community_id: str | None = None,
    page: int = 1, size: int = 20,
):
    """账单列表(分页)。"""
    query = select(Bill).options(selectinload(Bill.items))
    count_query = select(func.count()).select_from(Bill)

    if status_filter:
        query = query.where(Bill.status == status_filter)
        count_query = count_query.where(Bill.status == status_filter)
    if property_id:
        query = query.where(Bill.property_id == property_id)
        count_query = count_query.where(Bill.property_id == property_id)
    if community_id:
        query = query.where(Bill.community_id == community_id)
        count_query = count_query.where(Bill.community_id == community_id)

    total = await db.scalar(count_query)
    result = await db.execute(
        query.order_by(Bill.created_at.desc()).offset((page - 1) * size).limit(size)
    )
    return {"items": result.scalars().all(), "total": total or 0}


async def get_bill(db: AsyncSession, bill_id: str) -> Bill:
    result = await db.execute(
        select(Bill).options(selectinload(Bill.items)).where(Bill.id == bill_id)
    )
    bill = result.scalar_one_or_none()
    if not bill:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="账单不存在")
    return bill


# ---------- 支付处理 ----------

async def create_payment(db: AsyncSession, data: PaymentCreate, operator_id: str) -> Payment:
    """
    创建支付记录(幂等: 相同 bill_id + payment_method + amount 不重复)。
    """
    idem_key = deterministic_hash(f"{data.bill_id}:{data.payment_method}:{data.amount}")

    existing = await db.scalar(
        select(Payment.id).where(Payment.idempotency_key == idem_key)
    )
    if existing:
        return await db.get(Payment, existing)

    payment = Payment(
        bill_id=data.bill_id,
        payment_method=data.payment_method,
        amount=data.amount,
        status="success",
        transaction_id=data.transaction_id,
        receipt_url=data.receipt_url,
        operator_id=operator_id,
        remark=data.remark,
        idempotency_key=idem_key,
    )
    db.add(payment)

    # 更新账单已付金额和状态
    bill = await get_bill(db, data.bill_id)
    bill.paid_amount += data.amount
    if bill.paid_amount >= bill.total_amount:
        bill.status = "paid"
    elif bill.paid_amount > Decimal("0"):
        bill.status = "partial_paid"

    await db.flush()
    await db.refresh(payment)
    return payment


async def list_payments(
    db: AsyncSession, *, bill_id: str | None = None, page: int = 1, size: int = 20,
):
    query = select(Payment)
    count_query = select(func.count()).select_from(Payment)

    if bill_id:
        query = query.where(Payment.bill_id == bill_id)
        count_query = count_query.where(Payment.bill_id == bill_id)

    total = await db.scalar(count_query)
    result = await db.execute(
        query.order_by(Payment.created_at.desc()).offset((page - 1) * size).limit(size)
    )
    return {"items": result.scalars().all(), "total": total or 0}


# ---------- 预存管理 ----------

async def deposit_prepaid(db: AsyncSession, data: PrepaidDepositRequest) -> PrepaidAccount:
    """预存充值。"""
    account = await db.scalar(
        select(PrepaidAccount).where(PrepaidAccount.owner_id == data.owner_id)
    )
    if not account:
        account = PrepaidAccount(owner_id=data.owner_id, balance=Decimal("0.00"))
        db.add(account)
        await db.flush()
        await db.refresh(account)

    account.balance += data.amount

    tx = PrepaidTransaction(
        account_id=account.id,
        transaction_type="deposit",
        amount=data.amount,
        remark=data.remark,
    )
    db.add(tx)
    await db.flush()
    await db.refresh(account)
    return account


async def get_prepaid_account(db: AsyncSession, owner_id: str) -> PrepaidAccount | None:
    return await db.scalar(
        select(PrepaidAccount).where(PrepaidAccount.owner_id == owner_id)
    )
