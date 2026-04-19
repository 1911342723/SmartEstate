"""
房产管理业务逻辑。
"""

from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from modules.property.domain.models import Property
from modules.property.schemas import PropertyCreate, PropertyResponse, PropertyListResponse


async def create_property(db: AsyncSession, data: PropertyCreate) -> PropertyResponse:
    """创建房产(幂等: 相同楼栋+单元+户号不重复创建)。"""
    stmt = select(Property).where(
        Property.building == data.building,
        Property.unit == data.unit,
        Property.room_number == data.room_number,
    )
    result = await db.execute(stmt)
    existing = result.scalar_one_or_none()
    if existing:
        return PropertyResponse.model_validate(existing)

    prop = Property(
        building=data.building,
        unit=data.unit,
        room_number=data.room_number,
        property_type=data.property_type,
        area=data.area,
        floor=data.floor,
        floor_plan_url=data.floor_plan_url,
    )
    db.add(prop)
    await db.flush()
    return PropertyResponse.model_validate(prop)


async def list_properties(
    db: AsyncSession,
    building: str | None = None,
    page: int = 1,
    size: int = 20,
) -> PropertyListResponse:
    """分页查询房产列表。"""
    base_query = select(Property)
    count_query = select(func.count(Property.id))

    if building:
        base_query = base_query.where(Property.building == building)
        count_query = count_query.where(Property.building == building)

    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    stmt = base_query.offset((page - 1) * size).limit(size).order_by(Property.created_at.desc())
    result = await db.execute(stmt)
    items = [PropertyResponse.model_validate(p) for p in result.scalars().all()]

    return PropertyListResponse(items=items, total=total)


async def get_property(db: AsyncSession, property_id: str) -> PropertyResponse:
    """获取单个房产。"""
    stmt = select(Property).where(Property.id == property_id)
    result = await db.execute(stmt)
    prop = result.scalar_one_or_none()
    if not prop:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Property not found")
    return PropertyResponse.model_validate(prop)
