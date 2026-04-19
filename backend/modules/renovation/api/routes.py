"""
装修模块 API 路由。
"""

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from infrastructure.event_bus import EventBus
from shared.auth import get_current_user
from modules.renovation.schemas import (
    RenovationApplicationCreate, RenovationApplicationResponse, ReviewRequest,
)
from modules.renovation.use_cases.manage_renovation import (
    create_application, get_application, list_applications, review_application,
)
from modules.renovation.use_cases.review_renovation import review_renovation_stream

router = APIRouter()


@router.post("/applications", response_model=RenovationApplicationResponse, status_code=201)
async def api_create_application(
    data: RenovationApplicationCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """提交装修申请。"""
    return await create_application(db, data, applicant_id=user["user_id"])


@router.get("/applications", response_model=list[RenovationApplicationResponse])
async def api_list_applications(
    review_status: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取装修申请列表。"""
    return await list_applications(db, review_status)


@router.get("/applications/{app_id}", response_model=RenovationApplicationResponse)
async def api_get_application(
    app_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取装修申请详情。"""
    return await get_application(db, app_id)


@router.post("/review/stream/{app_id}")
async def api_review_stream(
    app_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """AI 装修审图流式接口(SSE)。"""
    event_bus = EventBus()
    return StreamingResponse(
        review_renovation_stream(db, app_id, event_bus),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.post("/applications/{app_id}/approve", response_model=RenovationApplicationResponse)
async def api_approve_application(
    app_id: str,
    data: ReviewRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """人工审批通过装修申请。"""
    return await review_application(db, app_id, "approved", data.comment)


@router.post("/applications/{app_id}/reject", response_model=RenovationApplicationResponse)
async def api_reject_application(
    app_id: str,
    data: ReviewRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """人工审批驳回装修申请。"""
    return await review_application(db, app_id, "rejected", data.comment)
