"""
Redis 连接管理。
用于缓存与 Celery 消息代理。
"""

import redis.asyncio as aioredis

from app.core.settings import settings


_redis_pool: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    """获取全局 Redis 连接(惰性初始化)。"""
    global _redis_pool
    if _redis_pool is None:
        _redis_pool = aioredis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis_pool


async def close_redis() -> None:
    """关闭 Redis 连接池。"""
    global _redis_pool
    if _redis_pool is not None:
        await _redis_pool.close()
        _redis_pool = None
