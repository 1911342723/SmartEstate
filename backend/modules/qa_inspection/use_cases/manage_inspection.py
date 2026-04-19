"""
巡检任务管理。
"""

from geoalchemy2.functions import ST_MakePoint, ST_SetSRID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from modules.qa_inspection.domain.models import InspectionTask, QAInspection
from modules.qa_inspection.schemas import (
    InspectionTaskCreate, InspectionTaskResponse,
    InspectionTaskWithQAResponse, InspectionTaskListResponse,
)


async def create_task(db: AsyncSession, data: InspectionTaskCreate) -> InspectionTaskResponse:
    """创建巡检任务。"""
    task = InspectionTask(
        task_type=data.task_type,
        title=data.title,
        description=data.description,
        target_location=ST_SetSRID(ST_MakePoint(data.longitude, data.latitude), 4326),
        location_name=data.location_name,
        allowed_radius=data.allowed_radius,
        worker_id=data.worker_id,
        scheduled_date=data.scheduled_date,
    )
    db.add(task)
    await db.flush()
    return InspectionTaskResponse.model_validate(task)


async def submit_inspection(db: AsyncSession, data, worker_id: str):
    """提交巡检打卡(逻辑在 evaluate 中合并)。"""
    pass


async def list_tasks(
    db: AsyncSession,
    task_type: str | None = None,
    status: str | None = None,
) -> list[InspectionTaskResponse]:
    """列出巡检任务。"""
    stmt = select(InspectionTask)
    if task_type:
        stmt = stmt.where(InspectionTask.task_type == task_type)
    if status:
        stmt = stmt.where(InspectionTask.status == status)
    stmt = stmt.order_by(InspectionTask.scheduled_date.desc())
    result = await db.execute(stmt)
    return [InspectionTaskResponse.model_validate(t) for t in result.scalars().all()]


async def list_tasks_with_qa(
    db: AsyncSession,
    task_type: str | None = None,
    status: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> InspectionTaskListResponse:
    """列出巡检任务，附带最新一条 QA 评估的 AI 评分信息。"""
    # 子查询: 取每个 task 最新的一条 QA 评估
    qa_sub = (
        select(
            QAInspection.task_id,
            QAInspection.ai_score,
            QAInspection.ai_evaluation_summary,
            QAInspection.image_url,
            func.row_number()
            .over(partition_by=QAInspection.task_id, order_by=QAInspection.created_at.desc())
            .label("rn"),
        )
        .subquery()
    )
    latest_qa = aliased(qa_sub)

    # 主查询
    stmt = (
        select(
            InspectionTask.id,
            InspectionTask.task_type,
            InspectionTask.title,
            InspectionTask.description,
            InspectionTask.location_name,
            InspectionTask.worker_id,
            InspectionTask.scheduled_date,
            InspectionTask.status,
            InspectionTask.created_at,
            latest_qa.c.ai_score,
            latest_qa.c.ai_evaluation_summary,
            latest_qa.c.image_url,
        )
        .outerjoin(
            latest_qa,
            (InspectionTask.id == latest_qa.c.task_id) & (latest_qa.c.rn == 1),
        )
    )

    if task_type:
        stmt = stmt.where(InspectionTask.task_type == task_type)
    if status:
        stmt = stmt.where(InspectionTask.status == status)

    # 计数
    from sqlalchemy import func as sa_func
    count_stmt = select(sa_func.count()).select_from(InspectionTask)
    if task_type:
        count_stmt = count_stmt.where(InspectionTask.task_type == task_type)
    if status:
        count_stmt = count_stmt.where(InspectionTask.status == status)
    total = (await db.execute(count_stmt)).scalar() or 0

    # 分页
    stmt = stmt.order_by(InspectionTask.scheduled_date.desc())
    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)

    items = []
    for row in result.all():
        items.append(InspectionTaskWithQAResponse(
            id=row.id,
            task_type=row.task_type,
            title=row.title,
            description=row.description,
            location_name=row.location_name,
            worker_id=row.worker_id,
            scheduled_date=row.scheduled_date,
            status=row.status,
            created_at=row.created_at,
            ai_score=row.ai_score,
            ai_evaluation_summary=row.ai_evaluation_summary,
            image_url=row.image_url,
        ))

    return InspectionTaskListResponse(items=items, total=total)

