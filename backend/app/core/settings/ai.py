"""
AI 模型相关配置。
文本/多模态共用一个模型和端点;
向量嵌入独立使用阿里云 DashScope。
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class AISettings(BaseSettings):
    """AI 模型配置 - 文本 & 多模态(同一模型)。"""

    model_config = SettingsConfigDict(
        env_prefix="AI__",
        extra="ignore",
    )

    # OpenAI 格式 API (文本 + 多模态共用)
    api_key: str = ""
    api_base: str = "https://api.openai.com/v1"

    # 文本 & 多模态统一模型
    default_model: str = "gpt-4o"

    # 生成参数
    temperature: float = 0.3
    max_tokens: int = 4096

    # 请求限制
    request_timeout: int = 120
    max_retries: int = 3


class EmbeddingSettings(BaseSettings):
    """向量嵌入配置 - 阿里云 DashScope 独立端点。"""

    model_config = SettingsConfigDict(
        env_prefix="EMBEDDING__",
        extra="ignore",
    )

    api_key: str = ""
    api_base: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"

    model: str = "text-embedding-v3"
    dimensions: int = 1024
