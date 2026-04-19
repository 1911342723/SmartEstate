"""
数据大盘 API 路由。
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from shared.auth import get_current_user
from modules.dashboard.schemas import (
    DashboardStatsResponse,
    WorkOrderTrendResponse,
    CategoryDistribution,
    FinancialTrendResponse, OwnerStatsResponse
)
from modules.dashboard.use_cases.get_statistics import (
    get_dashboard_stats,
    get_work_order_trend,
    get_order_category_distribution,
    get_financial_trend, get_owner_stats
)

router = APIRouter()


@router.get("/stats", response_model=DashboardStatsResponse)
async def api_get_dashboard_stats(
    days: int = Query(default=30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取数据大盘统计数据。"""
    return await get_dashboard_stats(db, days=days)


@router.get("/work-order-trend", response_model=WorkOrderTrendResponse)
async def api_get_work_order_trend(
    days: int = Query(default=7, ge=1, le=30),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取工单趋势数据。"""
    return await get_work_order_trend(db, days=days)


@router.get("/order-category", response_model=list[CategoryDistribution])
async def api_get_order_category(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取工单分类分布。"""
    return await get_order_category_distribution(db)


@router.get("/financial-trend", response_model=FinancialTrendResponse)
async def api_get_financial_trend(
    months: int = Query(default=6, ge=1, le=12),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取财务收支趋势。"""
    return await get_financial_trend(db, months=months)

@router.get("/owner-stats", response_model=OwnerStatsResponse)
async def api_get_owner_stats(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取业主个人统计数据。"""
    return await get_owner_stats(db, user_id=user["user_id"])
