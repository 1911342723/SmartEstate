"""
通知模块 Pydantic Schemas。
"""

from datetime import datetime
from pydantic import BaseModel, Field


class NoticeCreate(BaseModel):
    community_id: str | None = None
    title: str = Field(..., max_length=256)
    content: str
    notice_type: str = "announcement"
    priority: str = "normal"
    publish_time: datetime | None = None
    expire_time: datetime | None = None


class NoticeUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    notice_type: str | None = None
    priority: str | None = None
    publish_time: datetime | None = None
    expire_time: datetime | None = None
    status: str | None = None


class NoticeResponse(BaseModel):
    id: str
    community_id: str | None
    title: str
    content: str
    notice_type: str
    priority: str
    publish_time: datetime | None
    expire_time: datetime | None
    status: str
    creator_id: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class NoticeListResponse(BaseModel):
    items: list[NoticeResponse]
    total: int
    page: int
    size: int


class UnreadCountResponse(BaseModel):
    count: int
