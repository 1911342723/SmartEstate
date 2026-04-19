"""
智能客服 - Pydantic Schema。
"""

from datetime import datetime
from pydantic import BaseModel, Field


class ChatSessionCreate(BaseModel):
    title: str = Field(default="新对话", max_length=256)


class ChatSessionResponse(BaseModel):
    id: str
    user_id: str
    title: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ChatMessageResponse(BaseModel):
    id: str
    session_id: str
    role: str
    content: str
    sources: dict | list | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ChatStreamRequest(BaseModel):
    """流式聊天请求。"""
    query: str = Field(..., min_length=1, max_length=2000)
    session_id: str | None = Field(default=None, description="会话ID, 为空则自动创建")
    top_k: int = Field(default=5, ge=1, le=20, description="RAG 检索数量")


class ChatSessionListResponse(BaseModel):
    items: list[ChatSessionResponse]
    total: int
