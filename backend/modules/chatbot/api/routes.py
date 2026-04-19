"""
智能客服 - API 路由。
"""

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from shared.auth import get_current_user
from modules.chatbot.schemas import (
    ChatSessionCreate, ChatSessionResponse,
    ChatMessageResponse, ChatStreamRequest,
    ChatSessionListResponse,
)
from modules.chatbot.use_cases.chat_service import (
    create_session,
    list_sessions,
    get_session_messages,
    chat_stream,
)

router = APIRouter()


@router.post("/sessions", response_model=ChatSessionResponse, status_code=201)
async def api_create_session(
    data: ChatSessionCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """创建聊天会话。"""
    return await create_session(db, user["user_id"], data)


@router.get("/sessions", response_model=ChatSessionListResponse)
async def api_list_sessions(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取当前用户的会话列表。"""
    return await list_sessions(db, user["user_id"], page, size)


@router.get("/sessions/{session_id}/messages", response_model=list[ChatMessageResponse])
async def api_get_session_messages(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取会话的消息历史。"""
    return await get_session_messages(db, session_id, user["user_id"])


@router.post("/chat/stream")
async def api_chat_stream(
    request: ChatStreamRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """流式聊天接口 (SSE)。"""
    return StreamingResponse(
        chat_stream(db, user["user_id"], request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
