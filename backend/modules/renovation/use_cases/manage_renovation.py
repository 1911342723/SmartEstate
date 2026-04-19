"""
装修申请管理逻辑。
"""

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.renovation.domain.models import RenovationApplication
from modules.renovation.schemas import RenovationApplicationCreate, RenovationApplicationResponse
from shared.utils import generate_order_number


async def create_application(
    db: AsyncSession,
    data: RenovationApplicationCreate,
    applicant_id: str,
) -> RenovationApplicationResponse:
    """创建装修申请。"""
    app = RenovationApplication(
        application_number=generate_order_number("RN"),
        property_id=data.property_id,
        applicant_id=applicant_id,
        renovation_company=data.renovation_company,
        renovation_description=data.renovation_description,
        planned_start_date=data.planned_start_date,
        planned_end_date=data.planned_end_date,
        blueprint_urls=data.blueprint_urls,
    )
    db.add(app)
    await db.flush()
    return RenovationApplicationResponse.model_validate(app)


async def get_application(db: AsyncSession, app_id: str) -> RenovationApplicationResponse:
    """获取装修申请详情。"""
    stmt = select(RenovationApplication).where(RenovationApplication.id == app_id)
    result = await db.execute(stmt)
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    return RenovationApplicationResponse.model_validate(app)


async def list_applications(
    db: AsyncSession,
    review_status: str | None = None,
):
    """列表查询(简版)。"""
    stmt = select(RenovationApplication)
    if review_status:
        stmt = stmt.where(RenovationApplication.review_status == review_status)
    stmt = stmt.order_by(RenovationApplication.created_at.desc())
    result = await db.execute(stmt)
    return result.scalars().all()


async def review_application(
    db: AsyncSession,
    app_id: str,
    status_to_set: str,
    comment: str | None = None,
) -> RenovationApplicationResponse:
    """人工审核(通过或拒绝)。"""
    stmt = select(RenovationApplication).where(RenovationApplication.id == app_id)
    result = await db.execute(stmt)
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    
    app.review_status = status_to_set
    if comment:
        app.reviewer_comment = comment
        
    await db.flush()
    return RenovationApplicationResponse.model_validate(app)
