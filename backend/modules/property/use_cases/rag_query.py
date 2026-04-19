"""
RAG 查询入口(委托给 manage_knowledge)。
"""

from sqlalchemy.ext.asyncio import AsyncSession

from modules.property.schemas import RAGQueryRequest, RAGQueryResponse
from modules.property.use_cases.manage_knowledge import (
    query_knowledge as _query,
    query_knowledge_stream as _query_stream,
)


async def query_knowledge(db: AsyncSession, request: RAGQueryRequest) -> RAGQueryResponse:
    return await _query(db, request)


async def query_knowledge_stream(db: AsyncSession, request: RAGQueryRequest):
    """流式查询知识库。"""
    async for chunk in _query_stream(db, request):
        yield chunk
