"""
物业知识库管理与 RAG 查询。
"""

from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from infrastructure.ai_client import create_embedding, create_chat_completion
from modules.property.domain.models import PropertyKnowledge
from modules.property.schemas import (
    KnowledgeCreate, KnowledgeResponse, KnowledgeUpdate,
    KnowledgeListResponse,
    RAGQueryRequest, RAGQueryResponse,
)


async def list_knowledge(
    db: AsyncSession,
    category: str | None = None,
    keyword: str | None = None,
    page: int = 1,
    size: int = 20,
) -> KnowledgeListResponse:
    """知识条目列表(分页、分类筛选、关键词搜索)。"""
    offset = (page - 1) * size
    base_query = select(PropertyKnowledge)

    if category:
        base_query = base_query.where(PropertyKnowledge.category == category)
    if keyword:
        pattern = f"%{keyword}%"
        base_query = base_query.where(
            or_(
                PropertyKnowledge.title.ilike(pattern),
                PropertyKnowledge.content.ilike(pattern),
            )
        )

    # 总数
    count_stmt = select(func.count()).select_from(base_query.subquery())
    total = (await db.execute(count_stmt)).scalar() or 0

    # 分页数据
    stmt = base_query.order_by(PropertyKnowledge.updated_at.desc()).offset(offset).limit(size)
    result = await db.execute(stmt)
    items = result.scalars().all()

    return KnowledgeListResponse(
        items=[KnowledgeResponse.model_validate(k) for k in items],
        total=total,
    )


async def get_knowledge(db: AsyncSession, knowledge_id: str) -> KnowledgeResponse:
    """获取单条知识详情。"""
    knowledge = await db.get(PropertyKnowledge, knowledge_id)
    if not knowledge:
        raise HTTPException(status_code=404, detail="知识条目不存在")
    return KnowledgeResponse.model_validate(knowledge)


async def update_knowledge(
    db: AsyncSession, knowledge_id: str, data: KnowledgeUpdate
) -> KnowledgeResponse:
    """更新知识条目(若内容变更则重新生成 embedding)。"""
    knowledge = await db.get(PropertyKnowledge, knowledge_id)
    if not knowledge:
        raise HTTPException(status_code=404, detail="知识条目不存在")

    update_data = data.model_dump(exclude_unset=True)
    need_reembed = "content" in update_data

    for key, value in update_data.items():
        setattr(knowledge, key, value)

    # 重新生成向量嵌入
    if need_reembed and knowledge.content:
        try:
            embeddings = await create_embedding(knowledge.content)
            knowledge.embedding = embeddings[0] if embeddings else None
        except Exception:
            pass  # embedding 失败不影响更新

    await db.flush()
    await db.refresh(knowledge)
    return KnowledgeResponse.model_validate(knowledge)


async def delete_knowledge(db: AsyncSession, knowledge_id: str) -> None:
    """删除知识条目。"""
    knowledge = await db.get(PropertyKnowledge, knowledge_id)
    if not knowledge:
        raise HTTPException(status_code=404, detail="知识条目不存在")
    await db.delete(knowledge)
    await db.flush()


async def list_categories(db: AsyncSession) -> list[str]:
    """获取所有知识分类。"""
    stmt = (
        select(PropertyKnowledge.category)
        .distinct()
        .order_by(PropertyKnowledge.category)
    )
    result = await db.execute(stmt)
    return [row[0] for row in result.all()]


async def create_knowledge(db: AsyncSession, data: KnowledgeCreate) -> KnowledgeResponse:
    """创建物业知识条目并生成向量嵌入。"""
    try:
        embeddings = await create_embedding(data.content)
    except Exception:
        embeddings = []

    knowledge = PropertyKnowledge(
        title=data.title,
        content=data.content,
        category=data.category,
        source_url=data.source_url,
        embedding=embeddings[0] if embeddings else None,
    )
    db.add(knowledge)
    await db.flush()
    return KnowledgeResponse.model_validate(knowledge)


async def query_knowledge(db: AsyncSession, request: RAGQueryRequest) -> RAGQueryResponse:
    """RAG 向量检索物业知识库, 并生成问答。支持降级(embedding/向量库不可用时直接用 LLM)。"""
    import logging
    logger = logging.getLogger(__name__)

    results: list[KnowledgeResponse] = []
    context = ""

    try:
        # 生成查询向量
        query_embedding = await create_embedding(request.query)

        # pgvector 相似度检索 (使用余弦距离)
        stmt = (
            select(PropertyKnowledge)
            .where(PropertyKnowledge.embedding.isnot(None))
            .order_by(PropertyKnowledge.embedding.cosine_distance(query_embedding[0]))
            .limit(request.top_k)
        )
        result = await db.execute(stmt)
        knowledge_items = result.scalars().all()

        results = [KnowledgeResponse.model_validate(k) for k in knowledge_items]

        # 构建 RAG 上下文
        context = "\n\n".join([
            f"[{k.title}]\n{k.content}" for k in knowledge_items
        ])
    except Exception as e:
        logger.warning(f"RAG 向量检索失败, 降级为纯 LLM 回答: {e}")
        # 降级: 尝试从数据库普通查询获取一些知识条目
        try:
            stmt = select(PropertyKnowledge).limit(request.top_k)
            result = await db.execute(stmt)
            knowledge_items = result.scalars().all()
            results = [KnowledgeResponse.model_validate(k) for k in knowledge_items]
            context = "\n\n".join([
                f"[{k.title}]\n{k.content}" for k in knowledge_items
            ])
        except Exception:
            logger.warning("数据库查询也失败, 将使用纯 LLM 回答")

    # 生成回答
    try:
        system_prompt = (
            "你是一个专业的物业管理助手。"
            "请根据提供的知识库内容回答用户的问题。"
            "如果知识库中没有相关信息，请根据你的专业知识给出合理回答。"
            "回答语言始终使用中文。"
        )

        user_content = f"问题: {request.query}"
        if context:
            user_content = f"知识库内容:\n{context}\n\n问题: {request.query}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ]

        response = await create_chat_completion(messages=messages)
        answer = response.choices[0].message.content if response.choices else None
    except Exception as e:
        logger.error(f"LLM 回答生成失败: {e}")
        answer = "抱歉，AI 助手暂时无法回答您的问题，请稍后重试。"

    return RAGQueryResponse(results=results, answer=answer)


async def query_knowledge_stream(db: AsyncSession, request: RAGQueryRequest):
    """RAG 向量检索物业知识库, 并生成流式问答。"""
    import logging
    import json
    logger = logging.getLogger(__name__)
    
    logger.info(f"开始流式查询: {request.query}")

    results: list[KnowledgeResponse] = []
    context = ""

    try:
        # 生成查询向量
        query_embedding = await create_embedding(request.query)
        logger.info("查询向量生成成功")

        # pgvector 相似度检索 (使用余弦距离)
        stmt = (
            select(PropertyKnowledge)
            .where(PropertyKnowledge.embedding.isnot(None))
            .order_by(PropertyKnowledge.embedding.cosine_distance(query_embedding[0]))
            .limit(request.top_k)
        )
        result = await db.execute(stmt)
        knowledge_items = result.scalars().all()
        
        logger.info(f"检索到 {len(knowledge_items)} 条知识")

        results = [KnowledgeResponse.model_validate(k) for k in knowledge_items]

        # 构建 RAG 上下文
        context = "\n\n".join([
            f"[{k.title}]\n{k.content}" for k in knowledge_items
        ])
    except Exception as e:
        logger.warning(f"RAG 向量检索失败, 降级为纯 LLM 回答: {e}")
        # 降级: 尝试从数据库普通查询获取一些知识条目
        try:
            stmt = select(PropertyKnowledge).limit(request.top_k)
            result = await db.execute(stmt)
            knowledge_items = result.scalars().all()
            results = [KnowledgeResponse.model_validate(k) for k in knowledge_items]
            context = "\n\n".join([
                f"[{k.title}]\n{k.content}" for k in knowledge_items
            ])
            logger.info(f"降级查询到 {len(knowledge_items)} 条知识")
        except Exception as ex:
            logger.warning(f"数据库查询也失败: {ex}, 将使用纯 LLM 回答")

    # 先发送知识库检索结果
    if results:
        sources_data = {
            "type": "sources",
            "data": [r.model_dump(mode="json") for r in results]
        }
        logger.info(f"发送 sources 数据: {len(results)} 条")
        yield f"data: {json.dumps(sources_data, ensure_ascii=False)}\n\n"

    # 生成流式回答
    try:
        system_prompt = (
            "你是一个专业的物业管理助手。"
            "请根据提供的知识库内容回答用户的问题。"
            "如果知识库中没有相关信息，请根据你的专业知识给出合理回答。"
            "回答语言始终使用中文。"
        )

        user_content = f"问题: {request.query}"
        if context:
            user_content = f"知识库内容:\n{context}\n\n问题: {request.query}"

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ]

        logger.info("开始调用 LLM 流式接口")
        stream = await create_chat_completion(messages=messages, stream=True)
        
        chunk_count = 0
        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                chunk_count += 1
                chunk_data = {
                    "type": "content",
                    "data": content
                }
                yield f"data: {json.dumps(chunk_data, ensure_ascii=False)}\n\n"
        
        logger.info(f"流式输出完成，共 {chunk_count} 个chunk")
        
        # 发送结束标记
        yield f"data: {json.dumps({'type': 'done'}, ensure_ascii=False)}\n\n"
        
    except Exception as e:
        logger.error(f"LLM 流式回答生成失败: {e}", exc_info=True)
        error_data = {
            "type": "error",
            "data": "抱歉，AI 助手暂时无法回答您的问题，请稍后重试。"
        }
        yield f"data: {json.dumps(error_data, ensure_ascii=False)}\n\n"
