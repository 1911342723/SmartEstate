"""
SmartEstate 配置入口。
所有环境变量通过 pydantic-settings 加载，禁止使用 os.getenv()。
"""

from app.core.settings.base import AppSettings
from app.core.settings.ai import AISettings, EmbeddingSettings
from app.core.settings.database import DatabaseSettings


class Settings(AppSettings):
    """聚合所有配置子类的顶层配置对象。"""

    ai: AISettings = AISettings()
    embedding: EmbeddingSettings = EmbeddingSettings()
    database: DatabaseSettings = DatabaseSettings()


settings = Settings()
