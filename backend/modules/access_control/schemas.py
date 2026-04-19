"""
门禁模块 Pydantic Schema。
"""

from datetime import datetime
from pydantic import BaseModel, Field


class AccessPointCreate(BaseModel):
    community_id: str | None = None
    name: str = Field(..., max_length=128)
    location_description: str | None = None
    device_id: str | None = None
    device_type: str | None = None
    config: dict | None = None


class AccessPointResponse(BaseModel):
    id: str
    community_id: str | None
    name: str
    location_description: str | None
    device_id: str | None
    device_type: str | None
    is_online: bool
    last_heartbeat: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class AccessPointListResponse(BaseModel):
    items: list[AccessPointResponse]
    total: int


class AccessPermissionCreate(BaseModel):
    user_id: str
    access_point_id: str
    permission_type: str = Field(default="permanent", pattern=r"^(permanent|temporary)$")
    access_method: str = Field(default="all")
    valid_from: datetime
    valid_until: datetime | None = None


class AccessPermissionResponse(BaseModel):
    id: str
    user_id: str
    access_point_id: str
    permission_type: str
    access_method: str
    valid_from: datetime
    valid_until: datetime | None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class AccessLogResponse(BaseModel):
    id: str
    access_point_id: str
    user_id: str | None
    access_method: str
    is_anomaly: bool
    anomaly_reason: str | None
    snapshot_url: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class AccessLogListResponse(BaseModel):
    items: list[AccessLogResponse]
    total: int


class VisitorPassCreate(BaseModel):
    visitor_name: str = Field(..., max_length=64)
    visitor_phone: str | None = None
    access_point_id: str
    valid_from: datetime
    valid_until: datetime
    max_uses: int | None = None


class VisitorPassResponse(BaseModel):
    id: str
    inviter_id: str
    visitor_name: str
    visitor_phone: str | None
    access_point_id: str
    pass_code: str
    valid_from: datetime
    valid_until: datetime
    max_uses: int | None
    used_count: int
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}
