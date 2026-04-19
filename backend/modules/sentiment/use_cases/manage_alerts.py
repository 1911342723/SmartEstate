"""
舆情预警管理。
"""

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.sentiment.domain.models import SentimentAlert
from modules.sentiment.schemas import SentimentAlertResponse, SentimentAlertApproval
from shared.utils import utc_now


async def list_alerts(
    db: AsyncSession,
    status_filter: str | None = None,
) -> list[SentimentAlertResponse]:
    """列出舆情预警。"""
    stmt = select(SentimentAlert)
    if status_filter:
        stmt = stmt.where(SentimentAlert.status == status_filter)
    stmt = stmt.order_by(SentimentAlert.created_at.desc())
    result = await db.execute(stmt)
    return [SentimentAlertResponse.model_validate(a) for a in result.scalars().all()]


async def approve_alert(
    db: AsyncSession,
    alert_id: str,
    data: SentimentAlertApproval,
    user_id: str,
) -> SentimentAlertResponse:
    """审批舆情预警(幂等: 已审批的不再变更)。"""
    stmt = select(SentimentAlert).where(SentimentAlert.id == alert_id)
    result = await db.execute(stmt)
    alert = result.scalar_one_or_none()

    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")

    # 幂等: 已审批直接返回
    if alert.is_approved is not None:
        return SentimentAlertResponse.model_validate(alert)

    alert.is_approved = data.is_approved
    alert.approved_by = user_id
    alert.status = "approved" if data.is_approved else "rejected"
    alert.resolved_at = utc_now()

    if data.modified_response:
        alert.ai_draft_response = data.modified_response

    await db.flush()
    return SentimentAlertResponse.model_validate(alert)
