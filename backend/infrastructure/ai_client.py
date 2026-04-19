"""
统一 OpenAI 格式 AI Client。
文本/多模态共用一个 Client;
向量嵌入使用阿里云 DashScope 独立 Client。
"""

from openai import AsyncOpenAI

from app.core.settings import settings


def get_ai_client() -> AsyncOpenAI:
    """获取文本/多模态 AI 客户端(共用)。"""
    return AsyncOpenAI(
        api_key=settings.ai.api_key,
        base_url=settings.ai.api_base,
        timeout=settings.ai.request_timeout,
        max_retries=settings.ai.max_retries,
    )


def get_embedding_client() -> AsyncOpenAI:
    """获取向量嵌入 AI 客户端(阿里云 DashScope)。"""
    return AsyncOpenAI(
        api_key=settings.embedding.api_key,
        base_url=settings.embedding.api_base,
        timeout=60,
        max_retries=3,
    )


async def create_chat_completion(
    messages: list[dict],
    model: str | None = None,
    temperature: float | None = None,
    max_tokens: int | None = None,
    stream: bool = False,
    **kwargs,
):
    """
    统一的 Chat Completion 调用(文本 & 多模态共用)。
    支持流式和非流式两种模式。
    """
    client = get_ai_client()
    return await client.chat.completions.create(
        model=model or settings.ai.default_model,
        messages=messages,
        temperature=temperature if temperature is not None else settings.ai.temperature,
        max_tokens=max_tokens or settings.ai.max_tokens,
        stream=stream,
        **kwargs,
    )


async def create_embedding(text: str | list[str]) -> list[list[float]]:
    """生成文本向量嵌入(阿里云 DashScope)。"""
    client = get_embedding_client()
    if isinstance(text, str):
        text = [text]

    response = await client.embeddings.create(
        model=settings.embedding.model,
        input=text,
        dimensions=settings.embedding.dimensions,
    )
    return [item.embedding for item in response.data]


async def create_vision_completion(
    image_url: str,
    prompt: str,
    model: str | None = None,
    **kwargs,
):
    """多模态视觉分析(与文本共用同一模型和端点)。"""
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": image_url}},
            ],
        }
    ]
    return await create_chat_completion(
        messages=messages,
        model=model or settings.ai.default_model,
        **kwargs,
    )
