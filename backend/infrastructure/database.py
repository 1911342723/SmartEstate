"""
异步数据库引擎与会话管理。
基于 SQLAlchemy 2.0 async API。
"""

from collections.abc import AsyncGenerator

import asyncpg
from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.settings import settings


engine = create_async_engine(
    settings.database.async_url,
    pool_size=settings.database.pool_size,
    max_overflow=settings.database.max_overflow,
    pool_recycle=settings.database.pool_recycle,
    echo=settings.database.echo,
)

async_session_factory = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """所有 ORM 模型的基类。"""
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI 依赖注入: 获取数据库会话。"""
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


from contextlib import asynccontextmanager as _acm


@_acm
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """非依赖注入场景的数据库会话上下文管理器。"""
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """
    初始化数据库。
    1. 连接 postgres 库创建 smart_estate (如果不存在)。
    2. 连接 smart_estate 创建扩展 (PostGIS, pgvector)。
    3. 创建所有业务表。
    """
    # 1. 尝试创建数据库 (异步通过 asyncpg 直接操作)
    conn = await asyncpg.connect(
        user=settings.database.user,
        password=settings.database.password,
        host=settings.database.host,
        port=settings.database.port,
        database="postgres",
    )
    try:
        exists = await conn.fetchval(
            "SELECT 1 FROM pg_database WHERE datname = $1", settings.database.name
        )
        if not exists:
            # CREATE DATABASE 不能在事务块中运行, 也不支持参数化 datname
            await conn.execute(f'CREATE DATABASE "{settings.database.name}"')
    finally:
        await conn.close()

    # 2. 创建扩展并同步表结构
    async with engine.begin() as conn:
        # 启用扩展
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))

        # 确保所有模型被导入(否则 create_all 发现不了)
        import modules.auth.domain.models  # noqa: F401
        import modules.property.domain.models  # noqa: F401
        import modules.financial.domain.models  # noqa: F401
        import modules.work_order.domain.models  # noqa: F401
        import modules.renovation.domain.models  # noqa: F401
        import modules.sentiment.domain.models  # noqa: F401
        import modules.qa_inspection.domain.models  # noqa: F401
        import modules.community.domain.models  # noqa: F401
        import modules.billing.domain.models  # noqa: F401
        import modules.tenant.domain.models  # noqa: F401
        import modules.parking.domain.models  # noqa: F401
        import modules.access_control.domain.models  # noqa: F401
        import modules.chatbot.domain.models  # noqa: F401
        import modules.notice.domain.models  # noqa: F401
        import shared.audit  # noqa: F401

        # 创建表
        await conn.run_sync(Base.metadata.create_all)


async def close_db() -> None:
    """关闭数据库连接池。"""
    await engine.dispose()
