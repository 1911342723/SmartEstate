"""
租客管理用例。
包含: 租客 CRUD、租约管理、入退住登记、投票、黑名单。
"""

from datetime import date

from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from modules.tenant.domain.models import (
    Tenant, LeaseContract, CheckInOutRecord,
    VoteTopic, OwnerVote, OwnerBlacklist,
)
from modules.tenant.schemas import (
    TenantCreate, LeaseCreate, CheckInOutCreate,
    VoteTopicCreate, CastVoteRequest, BlacklistCreate,
)
from shared.utils import deterministic_hash


# ===== 租客 =====

async def create_tenant(db: AsyncSession, data: TenantCreate) -> Tenant:
    tenant = Tenant(**data.model_dump())
    db.add(tenant)
    await db.flush()
    await db.refresh(tenant)
    return tenant


async def list_tenants(db: AsyncSession, *, page: int = 1, size: int = 20):
    count = await db.scalar(select(func.count()).select_from(Tenant))
    result = await db.execute(
        select(Tenant).order_by(Tenant.created_at.desc())
        .offset((page - 1) * size).limit(size)
    )
    return {"items": result.scalars().all(), "total": count or 0}


async def get_tenant(db: AsyncSession, tenant_id: str) -> Tenant:
    tenant = await db.get(Tenant, tenant_id)
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="租客不存在")
    return tenant


# ===== 租约 =====

async def create_lease(db: AsyncSession, data: LeaseCreate) -> LeaseContract:
    lease = LeaseContract(**data.model_dump())
    db.add(lease)
    await db.flush()
    await db.refresh(lease)
    return lease


async def list_leases(
    db: AsyncSession, *, status_filter: str | None = None,
    property_id: str | None = None, page: int = 1, size: int = 20,
):
    query = select(LeaseContract)
    count_query = select(func.count()).select_from(LeaseContract)

    if status_filter:
        query = query.where(LeaseContract.status == status_filter)
        count_query = count_query.where(LeaseContract.status == status_filter)
    if property_id:
        query = query.where(LeaseContract.property_id == property_id)
        count_query = count_query.where(LeaseContract.property_id == property_id)

    total = await db.scalar(count_query)
    result = await db.execute(
        query.order_by(LeaseContract.created_at.desc())
        .offset((page - 1) * size).limit(size)
    )
    return {"items": result.scalars().all(), "total": total or 0}


# ===== 入退住 =====

async def create_check_in_out(
    db: AsyncSession, data: CheckInOutCreate, operator_id: str,
) -> CheckInOutRecord:
    """入退住登记(幂等)。"""
    idem_key = deterministic_hash(
        f"{data.person_id}:{data.property_id}:{data.record_type}:{data.record_date}"
    )

    existing = await db.scalar(
        select(CheckInOutRecord.id).where(CheckInOutRecord.idempotency_key == idem_key)
    )
    if existing:
        return await db.get(CheckInOutRecord, existing)

    record = CheckInOutRecord(
        property_id=data.property_id,
        person_type=data.person_type,
        person_id=data.person_id,
        record_type=data.record_type,
        record_date=data.record_date,
        remark=data.remark,
        operator_id=operator_id,
        idempotency_key=idem_key,
    )
    db.add(record)
    await db.flush()
    await db.refresh(record)
    return record


# ===== 投票 =====

async def create_vote_topic(db: AsyncSession, data: VoteTopicCreate, creator_id: str) -> VoteTopic:
    topic = VoteTopic(**data.model_dump(), creator_id=creator_id)
    db.add(topic)
    await db.flush()
    await db.refresh(topic)
    return topic


async def list_vote_topics(db: AsyncSession, *, status_filter: str | None = None):
    query = select(VoteTopic)
    if status_filter:
        query = query.where(VoteTopic.status == status_filter)
    result = await db.execute(query.order_by(VoteTopic.created_at.desc()))
    return result.scalars().all()


async def cast_vote(db: AsyncSession, data: CastVoteRequest) -> OwnerVote:
    """业主投票(幂等: 同人同议题不重复)。"""
    idem_key = deterministic_hash(f"{data.owner_id}:{data.topic_id}")

    existing = await db.scalar(
        select(OwnerVote.id).where(OwnerVote.idempotency_key == idem_key)
    )
    if existing:
        return await db.get(OwnerVote, existing)

    # 获取面积权重
    from modules.property.domain.models import Property
    prop = await db.get(Property, data.property_id)
    area_weight = prop.area if prop else 1.0

    vote = OwnerVote(
        topic_id=data.topic_id,
        owner_id=data.owner_id,
        property_id=data.property_id,
        selected_option=data.selected_option,
        area_weight=area_weight,
        idempotency_key=idem_key,
    )
    db.add(vote)
    await db.flush()
    await db.refresh(vote)
    return vote


# ===== 黑名单 =====

async def add_to_blacklist(db: AsyncSession, data: BlacklistCreate, approved_by: str) -> OwnerBlacklist:
    entry = OwnerBlacklist(
        **data.model_dump(),
        approved_by=approved_by,
    )
    db.add(entry)
    await db.flush()
    await db.refresh(entry)
    return entry


async def remove_from_blacklist(db: AsyncSession, blacklist_id: str, removed_by: str) -> OwnerBlacklist:
    entry = await db.get(OwnerBlacklist, blacklist_id)
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="黑名单记录不存在")
    if entry.status == "removed":
        return entry  # 幂等
    entry.status = "removed"
    entry.removed_by = removed_by
    from shared.utils import utc_now
    entry.removed_at = utc_now()
    await db.flush()
    await db.refresh(entry)
    return entry


async def list_blacklist(db: AsyncSession, *, status_filter: str | None = None):
    query = select(OwnerBlacklist)
    if status_filter:
        query = query.where(OwnerBlacklist.status == status_filter)
    result = await db.execute(query.order_by(OwnerBlacklist.created_at.desc()))
    return result.scalars().all()
