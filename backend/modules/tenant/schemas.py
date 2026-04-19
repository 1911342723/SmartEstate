"""
租客模块 Pydantic Schema。
"""

from datetime import datetime, date
from decimal import Decimal
from pydantic import BaseModel, Field


# ---------- 租客 ----------

class TenantCreate(BaseModel):
    name: str = Field(..., max_length=64)
    phone: str = Field(..., pattern=r"^1[3-9]\d{9}$")
    id_card: str | None = None
    user_id: str | None = None
    emergency_contact: str | None = None
    emergency_phone: str | None = None


class TenantResponse(BaseModel):
    id: str
    name: str
    phone: str
    emergency_contact: str | None
    emergency_phone: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class TenantListResponse(BaseModel):
    items: list[TenantResponse]
    total: int


# ---------- 租约 ----------

class LeaseCreate(BaseModel):
    tenant_id: str
    property_id: str
    owner_id: str
    start_date: date
    end_date: date
    monthly_rent: Decimal = Field(..., gt=0)
    deposit: Decimal = Field(default=Decimal("0.00"), ge=0)


class LeaseResponse(BaseModel):
    id: str
    tenant_id: str
    property_id: str
    owner_id: str
    start_date: date
    end_date: date
    monthly_rent: Decimal
    deposit: Decimal
    payment_status: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class LeaseListResponse(BaseModel):
    items: list[LeaseResponse]
    total: int


# ---------- 入退住 ----------

class CheckInOutCreate(BaseModel):
    property_id: str
    person_type: str = Field(..., pattern=r"^(owner|tenant)$")
    person_id: str
    record_type: str = Field(..., pattern=r"^(check_in|check_out)$")
    record_date: date
    remark: str | None = None


class CheckInOutResponse(BaseModel):
    id: str
    property_id: str
    person_type: str
    person_id: str
    record_type: str
    record_date: date
    has_arrears: bool
    has_pending_repair: bool
    remark: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------- 投票 ----------

class VoteTopicCreate(BaseModel):
    community_id: str | None = None
    title: str = Field(..., max_length=256)
    description: str
    options: list[str]
    start_time: datetime
    end_time: datetime


class VoteTopicResponse(BaseModel):
    id: str
    community_id: str | None
    title: str
    description: str
    options: list
    start_time: datetime
    end_time: datetime
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class CastVoteRequest(BaseModel):
    topic_id: str
    owner_id: str
    property_id: str
    selected_option: str


# ---------- 黑名单 ----------

class BlacklistCreate(BaseModel):
    owner_id: str
    reason: str
    blacklist_type: str = Field(..., pattern=r"^(arrears|violation|other)$")
    restrictions: list[str] | None = None


class BlacklistResponse(BaseModel):
    id: str
    owner_id: str
    reason: str
    blacklist_type: str
    restrictions: list | None
    status: str
    approved_by: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
