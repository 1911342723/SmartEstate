"""
数据库配置。
支持 PostgreSQL 15+ (PostGIS + pgvector)。
"""

from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    """PostgreSQL 数据库配置。"""

    model_config = SettingsConfigDict(
        env_prefix="DATABASE__",
        extra="ignore",
    )

    host: str = "localhost"
    port: int = 5432
    user: str = "postgres"
    password: str = "postgres"
    name: str = "smart_estate"

    # 连接池
    pool_size: int = 20
    max_overflow: int = 10
    pool_recycle: int = 3600

    # Echo SQL (调试用)
    echo: bool = False

    @computed_field
    @property
    def async_url(self) -> str:
        """异步数据库 URL (asyncpg)。"""
        return (
            f"postgresql+asyncpg://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.name}"
        )

    @computed_field
    @property
    def sync_url(self) -> str:
        """同步数据库 URL (用于 Alembic 迁移)。"""
        return (
            f"postgresql://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.name}"
        )
