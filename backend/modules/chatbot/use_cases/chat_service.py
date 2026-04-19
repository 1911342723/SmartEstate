"""
智能客服 - 核心聊天服务。
支持 RAG 知识库检索 + 多轮对话 + SSE 流式输出。
"""

import json
import logging
from typing import AsyncGenerator

from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.ai_client import create_embedding, create_chat_completion
from modules.property.domain.models import PropertyKnowledge
from modules.property.schemas import KnowledgeResponse
from modules.chatbot.domain.models import ChatSession, ChatMessage
from modules.chatbot.schemas import (
    ChatSessionCreate, ChatSessionResponse,
    ChatMessageResponse, ChatStreamRequest,
    ChatSessionListResponse,
)

logger = logging.getLogger(__name__)

# 系统提示词
SYSTEM_PROMPT = (
    "你是「智驭社区」的智能客服助手，专注于为业主提供物业相关的专业服务。\n"
    "你的能力包括：解答物业缴费、报修流程、装修规定、停车管理、门禁通行等问题。\n"
    "回答规则：\n"
    "1. 始终使用中文回答\n"
    "2. 如果知识库中有相关信息，优先基于知识库内容回答\n"
    "3. 回答要简洁、专业、客观\n"
    "4. 如果无法确定答案，建议业主联系物业前台 010-88889999\n"
    "5. 使用标准的 Markdown 格式化回答"
)

# 多轮对话保留的最近消息数
MAX_HISTORY_MESSAGES = 10


async def create_session(
    db: AsyncSession, user_id: str, data: ChatSessionCreate
) -> ChatSessionResponse:
    """创建聊天会话。"""
    session = ChatSession(user_id=user_id, title=data.title)
    db.add(session)
    await db.flush()
    await db.refresh(session)
    return ChatSessionResponse.model_validate(session)


async def list_sessions(
    db: AsyncSession, user_id: str, page: int = 1, size: int = 20
) -> ChatSessionListResponse:
    """获取用户的会话列表。"""
    offset = (page - 1) * size

    # 总数
    count_stmt = select(func.count(ChatSession.id)).where(ChatSession.user_id == user_id)
    total = (await db.execute(count_stmt)).scalar() or 0

    # 分页
    stmt = (
        select(ChatSession)
        .where(ChatSession.user_id == user_id)
        .order_by(desc(ChatSession.updated_at))
        .offset(offset)
        .limit(size)
    )
    result = await db.execute(stmt)
    sessions = result.scalars().all()

    return ChatSessionListResponse(
        items=[ChatSessionResponse.model_validate(s) for s in sessions],
        total=total,
    )


async def get_session_messages(
    db: AsyncSession, session_id: str, user_id: str
) -> list[ChatMessageResponse]:
    """获取会话的消息历史。"""
    # 验证会话归属
    session = await db.get(ChatSession, session_id)
    if not session or session.user_id != user_id:
        return []

    stmt = (
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at)
    )
    result = await db.execute(stmt)
    messages = result.scalars().all()
    return [ChatMessageResponse.model_validate(m) for m in messages]


async def _rag_search(db: AsyncSession, query: str, top_k: int) -> tuple[list[KnowledgeResponse], str]:
    """RAG 向量检索知识库, 返回 (检索结果, 上下文文本)。"""
    results: list[KnowledgeResponse] = []
    context = ""

    try:
        query_embedding = await create_embedding(query)

        stmt = (
            select(PropertyKnowledge)
            .where(PropertyKnowledge.embedding.isnot(None))
            .order_by(PropertyKnowledge.embedding.cosine_distance(query_embedding[0]))
            .limit(top_k)
        )
        result = await db.execute(stmt)
        knowledge_items = result.scalars().all()

        results = [KnowledgeResponse.model_validate(k) for k in knowledge_items]
        context = "\n\n".join([f"[{k.title}]\n{k.content}" for k in knowledge_items])
        logger.info(f"RAG 检索到 {len(results)} 条知识")
    except Exception as e:
        logger.warning(f"RAG 检索失败, 降级: {e}")
        try:
            stmt = select(PropertyKnowledge).limit(top_k)
            result = await db.execute(stmt)
            knowledge_items = result.scalars().all()
            results = [KnowledgeResponse.model_validate(k) for k in knowledge_items]
            context = "\n\n".join([f"[{k.title}]\n{k.content}" for k in knowledge_items])
        except Exception:
            logger.warning("降级查询也失败")

    return results, context


async def _get_history_messages(db: AsyncSession, session_id: str) -> list[dict]:
    """获取最近的对话历史, 用于构建 LLM 上下文。"""
    stmt = (
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(desc(ChatMessage.created_at))
        .limit(MAX_HISTORY_MESSAGES)
    )
    result = await db.execute(stmt)
    messages = list(reversed(result.scalars().all()))
    return [{"role": m.role, "content": m.content} for m in messages]


async def chat_stream(
    db: AsyncSession, user_id: str, request: ChatStreamRequest
) -> AsyncGenerator[str, None]:
    """
    核心流式聊天。
    1. 创建/获取会话
    2. RAG 知识库检索
    3. 构建多轮对话上下文
    4. LLM 流式回答
    5. 保存消息
    """
    session_id = request.session_id

    # 1. 创建或获取会话
    if not session_id:
        session = ChatSession(
            user_id=user_id,
            title=request.query[:50],  # 用问题前50字作为标题
        )
        db.add(session)
        await db.flush()
        session_id = session.id
        logger.info(f"创建新会话: {session_id}")
    else:
        session = await db.get(ChatSession, session_id)
        if not session or session.user_id != user_id:
            yield f"data: {json.dumps({'type': 'error', 'data': '会话不存在或无权访问'}, ensure_ascii=False)}\n\n"
            return

    # 发送会话ID (前端需要知道)
    yield f"data: {json.dumps({'type': 'session', 'data': session_id}, ensure_ascii=False)}\n\n"

    # 保存用户消息
    user_msg = ChatMessage(
        session_id=session_id,
        role="user",
        content=request.query,
    )
    db.add(user_msg)
    await db.flush()

    # 2. RAG 检索
    yield f"data: {json.dumps({'type': 'status', 'data': '正在检索知识库'}, ensure_ascii=False)}\n\n"
    results, context = await _rag_search(db, request.query, request.top_k)

    # 发送知识来源
    if results:
        yield f"data: {json.dumps({'type': 'status', 'data': f'检索到 {len(results)} 条相关知识'}, ensure_ascii=False)}\n\n"
        sources_data = {
            "type": "sources",
            "data": [r.model_dump() for r in results],
        }
        yield f"data: {json.dumps(sources_data, ensure_ascii=False, default=str)}\n\n"
    else:
        yield f"data: {json.dumps({'type': 'status', 'data': '基于系统专业知识回答'}, ensure_ascii=False)}\n\n"

    # 3. 构建多轮对话上下文
    history = await _get_history_messages(db, session_id)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # 加入知识库上下文
    if context:
        messages.append({
            "role": "system",
            "content": f"以下是从知识库中检索到的相关信息，请参考回答：\n\n{context}",
        })

    # 加入历史消息 (排除刚保存的用户消息, 因为已在 history 里)
    for h in history[:-1]:  # 排除最后一条 (就是当前问题)
        messages.append(h)

    # 当前问题
    messages.append({"role": "user", "content": request.query})

    # 4. LLM 流式回答
    yield f"data: {json.dumps({'type': 'status', 'data': '正在生成'}, ensure_ascii=False)}\n\n"
    accumulated_content = ""
    try:
        stream = await create_chat_completion(messages=messages, stream=True)
        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                accumulated_content += content
                chunk_data = {"type": "content", "data": content}
                yield f"data: {json.dumps(chunk_data, ensure_ascii=False)}\n\n"

        logger.info(f"流式输出完成, 共 {len(accumulated_content)} 字符")
    except Exception as e:
        logger.error(f"LLM 流式回答失败: {e}", exc_info=True)
        error_msg = "抱歉，AI 助手暂时无法回答您的问题，请稍后重试。"
        accumulated_content = error_msg
        yield f"data: {json.dumps({'type': 'error', 'data': error_msg}, ensure_ascii=False)}\n\n"

    # 5. 保存助手消息
    assistant_msg = ChatMessage(
        session_id=session_id,
        role="assistant",
        content=accumulated_content,
        sources=[r.model_dump() for r in results] if results else None,
    )
    db.add(assistant_msg)

    # 更新会话时间
    if session:
        from shared.utils import utc_now
        session.updated_at = utc_now()

    await db.flush()

    # 发送结束标记
    yield f"data: {json.dumps({'type': 'done'}, ensure_ascii=False)}\n\n"
