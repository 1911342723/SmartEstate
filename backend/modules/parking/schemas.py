"""
停车模块 Pydantic Schema。
"""

from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class ParkingSpaceCreate(BaseModel):
    community_id: str | None = None
    space_number: str = Field(..., max_length=32)
    area: str | None = None
    floor: str | None = None
    space_type: str = Field(default="fixed", pattern=r"^(fixed|temporary|shared|monthly)$")
    owner_id: str | None = None
    plate_number: str | None = None
    monthly_fee: Decimal | None = None


class ParkingSpaceUpdate(BaseModel):
    space_type: str | None = None
    owner_id: str | None = None
    plate_number: str | None = None
    status: str | None = None
    monthly_fee: Decimal | None = None


class ParkingSpaceResponse(BaseModel):
    id: str
    community_id: str | None
    space_number: str
    area: str | None
    floor: str | None
    space_type: str
    owner_id: str | None
    plate_number: str | None
    status: str
    monthly_fee: Decimal | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ParkingSpaceListResponse(BaseModel):
    items: list[ParkingSpaceResponse]
    total: int


class ParkingRecordCreate(BaseModel):
    plate_number: str = Field(..., max_length=20)
    space_id: str | None = None
    enter_time: datetime
    parking_type: str = Field(default="temporary")


class ParkingRecordResponse(BaseModel):
    id: str
    space_id: str | None
    plate_number: str
    enter_time: datetime
    exit_time: datetime | None
    parking_fee: Decimal | None
    is_paid: bool
    parking_type: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ParkingRecordListResponse(BaseModel):
    items: list[ParkingRecordResponse]
    total: int


class MoveCarRequestCreate(BaseModel):
    target_plate: str = Field(..., max_length=20)
    reason: str | None = None


class MoveCarRequestResponse(BaseModel):
    id: str
    requester_id: str
    target_plate: str
    reason: str | None
    status: str
    notification_sent: bool
    created_at: datetime

    model_config = {"from_attributes": True}
