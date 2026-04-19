"""
工单模块 Pydantic Schema。
"""

from datetime import datetime
from pydantic import BaseModel, Field


class WorkOrderCreate(BaseModel):
    title: str = Field(..., max_length=128)
    description: str
    fault_category: str
    severity: str = Field(default="moderate")
    priority: str = Field(default="medium")
    property_id: str
    image_urls: list[str] | None = None
    latitude: float | None = None
    longitude: float | None = None


class WorkOrderUpdate(BaseModel):
    status: str | None = None
    assignee_id: str | None = None
    rating: int | None = Field(default=None, ge=1, le=5)
    review_comment: str | None = None


class WorkOrderResponse(BaseModel):
    id: str
    order_number: str
    title: str
    description: str
    fault_category: str
    severity: str
    priority: str
    status: str
    image_urls: list[str] | None
    ai_diagnosis: dict | None
    reporter_id: str
    assignee_id: str | None
    property_id: str
    created_at: datetime
    assigned_at: datetime | None
    completed_at: datetime | None
    rating: int | None

    model_config = {"from_attributes": True}


class WorkOrderListResponse(BaseModel):
    items: list[WorkOrderResponse]
    total: int


class RepairImageAnalysis(BaseModel):
    """AI 多模态报修分析结果。"""
    fault_category: str
    severity: str
    description: str
    required_tools: list[str]
    estimated_duration_hours: float
