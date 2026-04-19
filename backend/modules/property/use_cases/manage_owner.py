"""
业主管理业务逻辑。
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.property.domain.models import Owner
from modules.property.schemas import OwnerCreate, OwnerResponse


async def create_owner(db: AsyncSession, data: OwnerCreate) -> OwnerResponse:
    """创建业主(幂等: 相同手机号不重复创建)。"""
    stmt = select(Owner).where(Owner.phone == data.phone)
    result = await db.execute(stmt)
    existing = result.scalar_one_or_none()
    if existing:
        return OwnerResponse.model_validate(existing)

    owner = Owner(
        name=data.name,
        phone=data.phone,
        id_card=data.id_card,
        user_id=data.user_id,
    )
    db.add(owner)
    await db.flush()
    return OwnerResponse.model_validate(owner)
