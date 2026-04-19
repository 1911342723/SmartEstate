"""
房产模块 Pydantic Schema。
"""

from datetime import datetime
from pydantic import BaseModel, Field


class PropertyCreate(BaseModel):
    building: str = Field(..., max_length=32)
    unit: str = Field(..., max_length=16)
    room_number: str = Field(..., max_length=16)
    property_type: str = Field(default="residential")
    area: float = Field(..., gt=0)
    floor: int
    latitude: float | None = None
    longitude: float | None = None
    floor_plan_url: str | None = None


class PropertyResponse(BaseModel):
    id: str
    building: str
    unit: str
    room_number: str
    property_type: str
    area: float
    floor: int
    floor_plan_url: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class PropertyListResponse(BaseModel):
    items: list[PropertyResponse]
    total: int


class OwnerCreate(BaseModel):
    name: str = Field(..., max_length=64)
    phone: str = Field(..., pattern=r"^1[3-9]\d{9}$")
    id_card: str | None = None
    user_id: str | None = None


class OwnerResponse(BaseModel):
    id: str
    name: str
    phone: str
    created_at: datetime

    model_config = {"from_attributes": True}


class KnowledgeCreate(BaseModel):
    title: str = Field(..., max_length=256)
    content: str
    category: str = Field(..., max_length=64)
    source_url: str | None = None


class KnowledgeResponse(BaseModel):
    id: str
    title: str
    content: str
    category: str
    created_at: datetime

    model_config = {"from_attributes": True}


class RAGQueryRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)


class RAGQueryResponse(BaseModel):
    results: list[KnowledgeResponse]
    answer: str | None = None


class KnowledgeUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=256)
    content: str | None = None
    category: str | None = Field(default=None, max_length=64)
    source_url: str | None = None


class KnowledgeListResponse(BaseModel):
    items: list[KnowledgeResponse]
    total: int

