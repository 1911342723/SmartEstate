"""
停车管理用例。
"""

from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from modules.parking.domain.models import ParkingSpace, ParkingRecord, MoveCarRequest
from modules.parking.schemas import (
    ParkingSpaceCreate, ParkingSpaceUpdate,
    ParkingRecordCreate, MoveCarRequestCreate,
)
from shared.utils import deterministic_hash, utc_now


async def create_parking_space(db: AsyncSession, data: ParkingSpaceCreate) -> ParkingSpace:
    space = ParkingSpace(**data.model_dump())
    db.add(space)
    await db.flush()
    await db.refresh(space)
    return space


async def list_parking_spaces(
    db: AsyncSession, *, space_type: str | None = None,
    status_filter: str | None = None, community_id: str | None = None,
    page: int = 1, size: int = 20,
):
    query = select(ParkingSpace)
    count_query = select(func.count()).select_from(ParkingSpace)

    if space_type:
        query = query.where(ParkingSpace.space_type == space_type)
        count_query = count_query.where(ParkingSpace.space_type == space_type)
    if status_filter:
        query = query.where(ParkingSpace.status == status_filter)
        count_query = count_query.where(ParkingSpace.status == status_filter)
    if community_id:
        query = query.where(ParkingSpace.community_id == community_id)
        count_query = count_query.where(ParkingSpace.community_id == community_id)

    total = await db.scalar(count_query)
    result = await db.execute(
        query.order_by(ParkingSpace.space_number).offset((page - 1) * size).limit(size)
    )
    return {"items": result.scalars().all(), "total": total or 0}


async def update_parking_space(db: AsyncSession, space_id: str, data: ParkingSpaceUpdate) -> ParkingSpace:
    space = await db.get(ParkingSpace, space_id)
    if not space:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="车位不存在")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(space, k, v)
    await db.flush()
    await db.refresh(space)
    return space


async def create_parking_record(db: AsyncSession, data: ParkingRecordCreate) -> ParkingRecord:
    record = ParkingRecord(**data.model_dump())
    db.add(record)
    await db.flush()
    await db.refresh(record)
    return record


async def list_parking_records(
    db: AsyncSession, *, plate_number: str | None = None, page: int = 1, size: int = 20,
):
    query = select(ParkingRecord)
    count_query = select(func.count()).select_from(ParkingRecord)

    if plate_number:
        query = query.where(ParkingRecord.plate_number == plate_number)
        count_query = count_query.where(ParkingRecord.plate_number == plate_number)

    total = await db.scalar(count_query)
    result = await db.execute(
        query.order_by(ParkingRecord.created_at.desc()).offset((page - 1) * size).limit(size)
    )
    return {"items": result.scalars().all(), "total": total or 0}


async def create_move_car_request(
    db: AsyncSession, data: MoveCarRequestCreate, requester_id: str,
) -> MoveCarRequest:
    """挪车申请(幂等)。"""
    idem_key = deterministic_hash(f"{requester_id}:{data.target_plate}:{utc_now().strftime('%Y%m%d')}")

    existing = await db.scalar(
        select(MoveCarRequest.id).where(MoveCarRequest.idempotency_key == idem_key)
    )
    if existing:
        return await db.get(MoveCarRequest, existing)

    req = MoveCarRequest(
        requester_id=requester_id,
        target_plate=data.target_plate,
        reason=data.reason,
        idempotency_key=idem_key,
    )
    db.add(req)
    await db.flush()
    await db.refresh(req)
    return req
