"""
房产模块 API 路由。
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from shared.auth import get_current_user
from modules.property.schemas import (
    PropertyCreate, PropertyResponse, PropertyListResponse,
    OwnerCreate, OwnerResponse,
    KnowledgeCreate, KnowledgeResponse, KnowledgeUpdate, KnowledgeListResponse,
    RAGQueryRequest, RAGQueryResponse,
)
from modules.property.use_cases.manage_property import (
    create_property, list_properties, get_property,
)
from modules.property.use_cases.manage_owner import create_owner
from modules.property.use_cases.rag_query import query_knowledge

router = APIRouter()


@router.post("", response_model=PropertyResponse, status_code=201)
async def api_create_property(
    data: PropertyCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """新增房产。"""
    return await create_property(db, data)


@router.get("", response_model=PropertyListResponse)
async def api_list_properties(
    building: str | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """房产列表(分页)。"""
    return await list_properties(db, building=building, page=page, size=size)


# ============ 知识库管理 ============


@router.get("/knowledge/categories")
async def api_list_knowledge_categories(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取所有知识分类。"""
    from modules.property.use_cases.manage_knowledge import list_categories
    return await list_categories(db)


@router.get("/knowledge", response_model=KnowledgeListResponse)
async def api_list_knowledge(
    category: str | None = None,
    keyword: str | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """知识库列表(分页、分类筛选、关键词搜索)。"""
    from modules.property.use_cases.manage_knowledge import list_knowledge
    return await list_knowledge(db, category=category, keyword=keyword, page=page, size=size)


@router.post("/knowledge", response_model=KnowledgeResponse, status_code=201)
async def api_create_knowledge(
    data: KnowledgeCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """新增物业知识条目(RAG)。"""
    from modules.property.use_cases.manage_knowledge import create_knowledge
    return await create_knowledge(db, data)


@router.get("/knowledge/{knowledge_id}", response_model=KnowledgeResponse)
async def api_get_knowledge(
    knowledge_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取单条知识详情。"""
    from modules.property.use_cases.manage_knowledge import get_knowledge
    return await get_knowledge(db, knowledge_id)


@router.put("/knowledge/{knowledge_id}", response_model=KnowledgeResponse)
async def api_update_knowledge(
    knowledge_id: str,
    data: KnowledgeUpdate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """更新知识条目。"""
    from modules.property.use_cases.manage_knowledge import update_knowledge
    return await update_knowledge(db, knowledge_id, data)


@router.delete("/knowledge/{knowledge_id}", status_code=204)
async def api_delete_knowledge(
    knowledge_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """删除知识条目。"""
    from modules.property.use_cases.manage_knowledge import delete_knowledge
    await delete_knowledge(db, knowledge_id)


@router.post("/knowledge/query", response_model=RAGQueryResponse)
async def api_query_knowledge(
    request: RAGQueryRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """向量检索物业知识库。"""
    return await query_knowledge(db, request)


@router.post("/knowledge/query-stream")
async def api_query_knowledge_stream(
    request: RAGQueryRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """向量检索物业知识库(流式输出)。"""
    from fastapi.responses import StreamingResponse
    from modules.property.use_cases.rag_query import query_knowledge_stream
    
    return StreamingResponse(
        query_knowledge_stream(db, request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/{property_id}", response_model=PropertyResponse)
async def api_get_property(
    property_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取单个房产详情。"""
    return await get_property(db, property_id)


@router.post("/owners", response_model=OwnerResponse, status_code=201)
async def api_create_owner(
    data: OwnerCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """新增业主。"""
    return await create_owner(db, data)

