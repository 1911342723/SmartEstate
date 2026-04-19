"""
装修模块 Pydantic Schema。
"""

from datetime import date, datetime
from pydantic import BaseModel, Field


class RenovationApplicationCreate(BaseModel):
    property_id: str
    renovation_company: str | None = None
    renovation_description: str
    planned_start_date: date
    planned_end_date: date
    blueprint_urls: list[str] | None = None


class ReviewRequest(BaseModel):
    comment: str | None = None



class RenovationApplicationResponse(BaseModel):
    id: str
    application_number: str
    property_id: str
    review_status: str
    renovation_description: str
    planned_start_date: date
    planned_end_date: date
    ai_compliance_report: dict | None
    ai_risk_highlights: list | None
    reviewer_comment: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class RenovationReviewResult(BaseModel):
    """AI 装修审图结果。"""
    is_compliant: bool
    risk_level: str
    findings: list[dict]
    recommendations: list[str]
