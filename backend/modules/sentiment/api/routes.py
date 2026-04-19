"""
舆情模块 API 路由。
"""

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from infrastructure.event_bus import EventBus
from shared.auth import get_current_user
from modules.sentiment.schemas import (
    SentimentLogCreate, SentimentLogResponse,
    SentimentAlertResponse, SentimentAlertApproval,
)
from modules.sentiment.use_cases.analyze_sentiment import analyze_and_log
from modules.sentiment.use_cases.manage_alerts import list_alerts, approve_alert

router = APIRouter()


@router.post("/analyze", response_model=SentimentLogResponse)
async def api_analyze_sentiment(
    data: SentimentLogCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """分析单条文本情感。"""
    return await analyze_and_log(db, data)


@router.get("/alerts", response_model=list[SentimentAlertResponse])
async def api_list_alerts(
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """舆情预警列表。"""
    return await list_alerts(db, status=status)


@router.post("/alerts/{alert_id}/approve", response_model=SentimentAlertResponse)
async def api_approve_alert(
    alert_id: str,
    data: SentimentAlertApproval,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """审批舆情预警回应(幂等)。"""
    return await approve_alert(db, alert_id, data, user_id=user["user_id"])


@router.post("/analyze/stream")
async def api_batch_analyze_stream(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """批量舆情分析(SSE 流式)。"""
    from modules.sentiment.use_cases.batch_analysis import batch_analyze_stream
    event_bus = EventBus()
    return StreamingResponse(
        batch_analyze_stream(db, event_bus),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
