"""
物业管理系统 物业管理系统 - FastAPI 入口。
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.settings import settings
from app.core.middleware import SSEAwareGZipMiddleware
from infrastructure.database import init_db, close_db
from infrastructure.redis import close_redis

logger = logging.getLogger(__name__)

# SSE 路径豁免列表: 这些路径不会被 GZip 压缩, 避免流被缓冲
_SSE_PATH_PATTERNS: list[str] = [
    "/api/v1/chat/stream",
    "/api/v1/skills/",
    "/api/v1/work-orders/stream",
    "/api/v1/renovation/review/stream",
    "/api/v1/financial/analysis/stream",
    "/api/v1/inspection/evaluate/stream",
    "/api/v1/sentiment/analyze/stream",
    "/api/v1/properties/knowledge/query-stream",
    "/api/v1/chatbot/chat/stream",
]


def create_app() -> FastAPI:
    """应用工厂。"""
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # 中间件注册
    _register_middlewares(app)

    # 路由注册
    _register_routes(app)

    # 生命周期事件
    _register_events(app)

    return app


def _register_middlewares(app: FastAPI) -> None:
    """注册中间件(顺序敏感)。"""
    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # SSE 感知的 GZip 中间件
    app.add_middleware(
        SSEAwareGZipMiddleware,
        minimum_size=1000,
        sse_path_patterns=_SSE_PATH_PATTERNS,
    )


def _register_routes(app: FastAPI) -> None:
    """注册 API 路由。"""
    from modules.property.api.routes import router as property_router
    from modules.work_order.api.routes import router as work_order_router
    from modules.renovation.api.routes import router as renovation_router
    from modules.financial.api.routes import router as financial_router
    from modules.qa_inspection.api.routes import router as inspection_router
    from modules.sentiment.api.routes import router as sentiment_router
    from modules.auth.api.routes import router as auth_router
    from modules.dashboard.api.routes import router as dashboard_router
    from modules.community.api.routes import router as community_router
    from modules.billing.api.routes import router as billing_router
    from modules.tenant.api.routes import router as tenant_router
    from modules.parking.api.routes import router as parking_router
    from modules.access_control.api.routes import router as access_control_router
    from modules.notice.api.routes import router as notice_router
    from modules.data_exchange.api.routes import router as data_exchange_router
    from modules.chatbot.api.routes import router as chatbot_router

    app.include_router(auth_router, prefix="/api/v1/auth", tags=["Auth"])
    app.include_router(dashboard_router, prefix="/api/v1/dashboard", tags=["Dashboard"])
    app.include_router(property_router, prefix="/api/v1/properties", tags=["Property"])
    app.include_router(work_order_router, prefix="/api/v1/work-orders", tags=["WorkOrder"])
    app.include_router(renovation_router, prefix="/api/v1/renovation", tags=["Renovation"])
    app.include_router(financial_router, prefix="/api/v1/financial", tags=["Financial"])
    app.include_router(inspection_router, prefix="/api/v1/inspection", tags=["Inspection"])
    app.include_router(sentiment_router, prefix="/api/v1/sentiment", tags=["Sentiment"])
    app.include_router(community_router, prefix="/api/v1/communities", tags=["Community"])
    app.include_router(billing_router, prefix="/api/v1/billing", tags=["Billing"])
    app.include_router(tenant_router, prefix="/api/v1/tenant", tags=["Tenant"])
    app.include_router(parking_router, prefix="/api/v1/parking", tags=["Parking"])
    app.include_router(access_control_router, prefix="/api/v1/access-control", tags=["AccessControl"])
    app.include_router(notice_router, prefix="/api/v1/notices", tags=["Notice"])
    app.include_router(data_exchange_router, prefix="/api/v1/data-exchange", tags=["DataExchange"])
    app.include_router(chatbot_router, prefix="/api/v1/chatbot", tags=["Chatbot"])

    @app.get("/health")
    async def health_check():
        return {"status": "healthy", "version": settings.app_version}


def _register_events(app: FastAPI) -> None:
    """注册生命周期事件。"""

    @app.on_event("startup")
    async def on_startup():
        logger.info(f"Starting {settings.app_name} v{settings.app_version}")
        if settings.debug:
            await init_db()
            logger.info("Development mode: database tables auto-created")
            # 插入示例数据
            from infrastructure.seed_data import seed_demo_data
            from infrastructure.database import get_db_session
            async with get_db_session() as db:
                await seed_demo_data(db)

    @app.on_event("shutdown")
    async def on_shutdown():
        await close_db()
        await close_redis()
        logger.info("Application shutdown complete")


app = create_app()
