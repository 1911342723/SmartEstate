"""
收费项目与计费规则管理用例。
"""

from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from modules.billing.domain.models import ChargeItem, ChargingRule, LateFeeRule
from modules.billing.schemas import (
    ChargeItemCreate, ChargeItemUpdate, ChargingRuleCreate, LateFeeRuleCreate,
)


# ---------- 收费项目 ----------

async def create_charge_item(db: AsyncSession, data: ChargeItemCreate) -> ChargeItem:
    item = ChargeItem(**data.model_dump())
    db.add(item)
    await db.flush()
    await db.refresh(item)
    return item


async def list_charge_items(
    db: AsyncSession, *, category: str | None = None, community_id: str | None = None,
    page: int = 1, size: int = 20,
):
    query = select(ChargeItem)
    count_query = select(func.count()).select_from(ChargeItem)

    if category:
        query = query.where(ChargeItem.category == category)
        count_query = count_query.where(ChargeItem.category == category)
    if community_id:
        query = query.where(ChargeItem.community_id == community_id)
        count_query = count_query.where(ChargeItem.community_id == community_id)

    total = await db.scalar(count_query)
    result = await db.execute(
        query.order_by(ChargeItem.created_at.desc()).offset((page - 1) * size).limit(size)
    )
    return {"items": result.scalars().all(), "total": total or 0}


async def update_charge_item(db: AsyncSession, item_id: str, data: ChargeItemUpdate) -> ChargeItem:
    item = await db.get(ChargeItem, item_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="收费项目不存在")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
    await db.flush()
    await db.refresh(item)
    return item


# ---------- 计费规则 ----------

async def create_charging_rule(db: AsyncSession, data: ChargingRuleCreate) -> ChargingRule:
    rule = ChargingRule(**data.model_dump())
    db.add(rule)
    await db.flush()
    await db.refresh(rule)
    return rule


async def list_charging_rules(db: AsyncSession, charge_item_id: str):
    result = await db.execute(
        select(ChargingRule)
        .where(ChargingRule.charge_item_id == charge_item_id)
        .order_by(ChargingRule.effective_from.desc())
    )
    return result.scalars().all()


# ---------- 滞纳金规则 ----------

async def create_late_fee_rule(db: AsyncSession, data: LateFeeRuleCreate) -> LateFeeRule:
    rule = LateFeeRule(**data.model_dump())
    db.add(rule)
    await db.flush()
    await db.refresh(rule)
    return rule


async def list_late_fee_rules(db: AsyncSession, community_id: str | None = None):
    query = select(LateFeeRule)
    if community_id:
        query = query.where(LateFeeRule.community_id == community_id)
    result = await db.execute(query.order_by(LateFeeRule.created_at.desc()))
    return result.scalars().all()
