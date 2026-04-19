"""
小区模块 Pydantic Schema。
"""

from datetime import datetime
from pydantic import BaseModel, Field


class CommunityCreate(BaseModel):
    name: str = Field(..., max_length=128)
    address: str = Field(..., max_length=256)
    contact_phone: str | None = None
    contact_person: str | None = None
    total_buildings: int = Field(default=0, ge=0)
    total_units: int = Field(default=0, ge=0)
    total_area: float | None = None
    description: str | None = None


class CommunityUpdate(BaseModel):
    name: str | None = None
    address: str | None = None
    contact_phone: str | None = None
    contact_person: str | None = None
    total_buildings: int | None = None
    total_units: int | None = None
    total_area: float | None = None
    description: str | None = None
    is_active: bool | None = None


class CommunityResponse(BaseModel):
    id: str
    name: str
    address: str
    contact_phone: str | None
    contact_person: str | None
    total_buildings: int
    total_units: int
    total_area: float | None
    description: str | None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class CommunityListResponse(BaseModel):
    items: list[CommunityResponse]
    total: int
