"""
数据大盘模块的 Pydantic 模型。
"""

from pydantic import BaseModel
from datetime import datetime


class DashboardStatsResponse(BaseModel):
    """数据大盘统计响应"""
    total_properties: int
    active_work_orders: int
    completed_today: int
    urgent_orders: int
    total_ledger_entries: int
    total_revenue: float
    total_expense: float
    total_inspections: int
    property_growth: float
    order_growth: float


class TrendDataPoint(BaseModel):
    """趋势数据点"""
    date: str
    value: int


class WorkOrderTrendResponse(BaseModel):
    """工单趋势响应"""
    dates: list[str]
    new_orders: list[int]
    completed_orders: list[int]


class CategoryDistribution(BaseModel):
    """分类分布"""
    name: str
    value: int


class FinancialTrendResponse(BaseModel):
    """财务趋势响应"""
    months: list[str]
    income: list[float]
    expense: list[float]

class OwnerStatsResponse(BaseModel):
    """业主个人统计响应"""
    property_count: int
    repair_count: int
    unpaid_bills: int
