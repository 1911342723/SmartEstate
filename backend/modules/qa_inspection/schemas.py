"""
巡检模块 Pydantic Schema。
"""

from datetime import datetime
from pydantic import BaseModel, Field


class InspectionTaskCreate(BaseModel):
    task_type: str
    title: str = Field(..., max_length=128)
    description: str | None = None
    latitude: float
    longitude: float
    location_name: str
    allowed_radius: float = 50.0
    worker_id: str
    scheduled_date: datetime


class InspectionTaskResponse(BaseModel):
    id: str
    task_type: str
    title: str
    location_name: str
    worker_id: str
    scheduled_date: datetime
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class InspectionTaskWithQAResponse(BaseModel):
    """包含 AI 评估信息的任务响应。"""
    id: str
    task_type: str
    title: str
    description: str | None = None
    location_name: str
    worker_id: str
    scheduled_date: datetime
    status: str
    created_at: datetime
    # QA 评估数据
    ai_score: int | None = None
    ai_evaluation_summary: str | None = None
    image_url: str | None = None

    model_config = {"from_attributes": True}


class InspectionTaskListResponse(BaseModel):
    """巡检任务分页列表。"""
    items: list[InspectionTaskWithQAResponse]
    total: int


class InspectionSubmit(BaseModel):
    task_id: str
    image_url: str
    latitude: float
    longitude: float
    image_exif: dict | None = None


class InspectionResponse(BaseModel):
    id: str
    task_id: str
    worker_id: str
    image_url: str
    distance_to_target: float | None
    location_verified: bool
    ai_score: int | None
    ai_evaluation_summary: str | None
    ai_deduction_reasons: list | None
    created_at: datetime

    model_config = {"from_attributes": True}
