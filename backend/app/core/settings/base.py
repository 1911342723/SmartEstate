"""
基础应用配置。
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    """应用基础配置。"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )

    # 应用基本信息
    app_name: str = "SmartEstate"
    app_version: str = "1.0.0"
    debug: bool = False

    # 服务端口
    host: str = "0.0.0.0"
    port: int = 8000

    # JWT 认证
    secret_key: str = "smart-estate-secret-key-change-in-production"
    access_token_expire_minutes: int = 60 * 24

    # CORS
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Celery
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"
