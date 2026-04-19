"""
工单管理核心业务逻辑。
"""

from fastapi import HTTPException, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from modules.work_order.domain.models import WorkOrder, WorkOrderLog
from modules.work_order.schemas import (
    WorkOrderCreate, WorkOrderUpdate, WorkOrderResponse, WorkOrderListResponse,
)
from shared.utils import utc_now


async def create_work_order(
    db: AsyncSession,
    data: WorkOrderCreate,
    reporter_id: str,
) -> WorkOrderResponse:
    """创建工单。"""
    order = WorkOrder(
        title=data.title,
        description=data.description,
        fault_category=data.fault_category,
        severity=data.severity,
        priority=data.priority,
        property_id=data.property_id,
        reporter_id=reporter_id,
        image_urls=data.image_urls,
    )
    db.add(order)
    await db.flush()

    # 记录操作日志
    log = WorkOrderLog(
        work_order_id=order.id,
        operator_id=reporter_id,
        action="create",
        to_status="pending",
        remark="Work order created",
    )
    db.add(log)
    await db.flush()

    return WorkOrderResponse.model_validate(order)


async def list_work_orders(
    db: AsyncSession,
    status: str | None = None,
    fault_category: str | None = None,
    page: int = 1,
    size: int = 20,
) -> WorkOrderListResponse:
    """分页查询工单列表。"""
    base_query = select(WorkOrder)
    count_query = select(func.count(WorkOrder.id))

    if status:
        base_query = base_query.where(WorkOrder.status == status)
        count_query = count_query.where(WorkOrder.status == status)
    if fault_category:
        base_query = base_query.where(WorkOrder.fault_category == fault_category)
        count_query = count_query.where(WorkOrder.fault_category == fault_category)

    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    stmt = base_query.offset((page - 1) * size).limit(size).order_by(WorkOrder.created_at.desc())
    result = await db.execute(stmt)
    items = [WorkOrderResponse.model_validate(o) for o in result.scalars().all()]

    return WorkOrderListResponse(items=items, total=total)


async def get_work_order(db: AsyncSession, order_id: str) -> WorkOrderResponse:
    """获取单个工单详情。"""
    stmt = select(WorkOrder).where(WorkOrder.id == order_id)
    result = await db.execute(stmt)
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Work order not found")
    return WorkOrderResponse.model_validate(order)


async def update_work_order(
    db: AsyncSession,
    order_id: str,
    data: WorkOrderUpdate,
    operator_id: str,
) -> WorkOrderResponse:
    """更新工单(幂等: 目标状态已达成则直接返回200)。"""
    stmt = select(WorkOrder).where(WorkOrder.id == order_id)
    result = await db.execute(stmt)
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Work order not found")

    from_status = order.status

    # 幂等: 如果目标状态已达成, 直接返回
    if data.status and order.status == data.status:
        return WorkOrderResponse.model_validate(order)

    if data.status:
        order.status = data.status
        if data.status == "assigned":
            order.assigned_at = utc_now()
        elif data.status == "completed":
            order.completed_at = utc_now()

    if data.assignee_id:
        order.assignee_id = data.assignee_id

    if data.rating is not None:
        order.rating = data.rating
        order.review_comment = data.review_comment

    # 记录日志
    log = WorkOrderLog(
        work_order_id=order.id,
        operator_id=operator_id,
        action="update",
        from_status=from_status,
        to_status=data.status or from_status,
    )
    db.add(log)
    await db.flush()

    return WorkOrderResponse.model_validate(order)
