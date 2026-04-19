"""
工单模块 API 路由。
"""

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from shared.auth import get_current_user
from modules.work_order.schemas import (
    WorkOrderCreate, WorkOrderUpdate, WorkOrderResponse, WorkOrderListResponse,
)
from modules.work_order.use_cases.manage_work_order import (
    create_work_order, list_work_orders, get_work_order, update_work_order,
)

router = APIRouter()


@router.post("", response_model=WorkOrderResponse, status_code=201)
async def api_create_work_order(
    data: WorkOrderCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """创建工单(自助报修)。"""
    return await create_work_order(db, data, reporter_id=user["user_id"])


@router.get("", response_model=WorkOrderListResponse)
async def api_list_work_orders(
    status: str | None = None,
    fault_category: str | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """工单列表(分页, 可按状态/类型筛选)。"""
    return await list_work_orders(
        db, status=status, fault_category=fault_category, page=page, size=size,
    )


@router.get("/{order_id}", response_model=WorkOrderResponse)
async def api_get_work_order(
    order_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取工单详情。"""
    return await get_work_order(db, order_id)


@router.patch("/{order_id}", response_model=WorkOrderResponse)
async def api_update_work_order(
    order_id: str,
    data: WorkOrderUpdate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """更新工单状态(幂等: 同状态不抛错)。"""
    return await update_work_order(db, order_id, data, operator_id=user["user_id"])
