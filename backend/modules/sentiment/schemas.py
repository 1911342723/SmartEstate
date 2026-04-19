"""
舆情模块 Pydantic Schema。
"""

from datetime import datetime
from pydantic import BaseModel, Field


class SentimentLogCreate(BaseModel):
    source: str
    source_id: str | None = None
    original_text: str


class SentimentLogResponse(BaseModel):
    id: str
    source: str
    original_text: str
    sentiment_score: float
    sentiment_level: str
    extracted_topic: str | None
    keywords: list | None
    created_at: datetime

    model_config = {"from_attributes": True}


class SentimentAlertResponse(BaseModel):
    id: str
    topic: str
    negative_count: int
    avg_sentiment_score: float
    ai_draft_response: str | None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class SentimentAlertApproval(BaseModel):
    is_approved: bool
    modified_response: str | None = None
