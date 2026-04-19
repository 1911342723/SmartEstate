"""
巡检模块 API 路由。
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from infrastructure.event_bus import EventBus
from shared.auth import get_current_user
from modules.qa_inspection.schemas import (
    InspectionTaskCreate, InspectionTaskResponse,
    InspectionSubmit, InspectionResponse,
    InspectionTaskListResponse,
)
from modules.qa_inspection.use_cases.manage_inspection import (
    create_task, submit_inspection, list_tasks, list_tasks_with_qa,
)

router = APIRouter()


@router.get("", response_model=InspectionTaskListResponse)
async def api_list_inspection(
    type: str | None = Query(None, description="任务类型: cleaning/greenery/security/facility"),
    status: str | None = Query(None, description="状态过滤"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """保洁绿化管理列表 (含 AI 评分)。"""
    return await list_tasks_with_qa(db, task_type=type, status=status, page=page, page_size=page_size)


@router.post("/tasks", response_model=InspectionTaskResponse, status_code=201)
async def api_create_task(
    data: InspectionTaskCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """创建巡检任务。"""
    from sqlalchemy.exc import IntegrityError
    try:
        result = await create_task(db, data)
        await db.commit()
        return result
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=400, detail="指派的工人不存在，请选择有效的员工")


@router.get("/tasks", response_model=list[InspectionTaskResponse])
async def api_list_tasks(
    task_type: str | None = None,
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """巡检任务列表。"""
    return await list_tasks(db, task_type=task_type, status=status)


@router.post("/evaluate/stream")
async def api_submit_and_evaluate(
    data: InspectionSubmit,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """提交巡检并 AI 评估(SSE 流式)。"""
    from modules.qa_inspection.use_cases.evaluate_inspection import evaluate_stream
    event_bus = EventBus()
    return StreamingResponse(
        evaluate_stream(db, data, worker_id=user["user_id"], event_bus=event_bus),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )

