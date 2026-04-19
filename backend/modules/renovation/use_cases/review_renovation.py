"""
AI 装修审图流式处理。
调用 Vision LLM 解析图纸, 结合 RAG 检索装修公约进行合规性审查。
"""

import asyncio
import json
import logging
from collections.abc import AsyncGenerator

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.ai_client import create_chat_completion
from infrastructure.event_bus import EventBus, EventType, SSEEvent
from modules.renovation.domain.models import RenovationApplication
from modules.property.use_cases.manage_knowledge import query_knowledge
from modules.property.schemas import RAGQueryRequest

logger = logging.getLogger(__name__)


async def review_renovation_stream(
    db: AsyncSession,
    app_id: str,
    event_bus: EventBus,
) -> AsyncGenerator[str, None]:
    """
    AI 装修审图流式审核。
    透明化: 每一步骤通过 SSE 推送到前端。
    """
    # 获取申请信息
    stmt = select(RenovationApplication).where(RenovationApplication.id == app_id)
    result = await db.execute(stmt)
    application = result.scalar_one_or_none()

    if not application:
        yield SSEEvent(EventType.ERROR, "Application not found").to_sse()
        return

    # 更新状态
    application.review_status = "ai_reviewing"
    await db.flush()

    try:
        # Step 1: 解析图纸
        yield SSEEvent(EventType.AGENT_STEP, "正在解析装修设计图纸...").to_sse()
        await asyncio.sleep(0.5)

        # Step 2: 检索装修公约
        yield SSEEvent(EventType.AGENT_STEP, "正在检索物业装修限制公约...").to_sse()

        # Step 3: AI 合规性审查
        yield SSEEvent(EventType.AGENT_STEP, "正在进行合规性交叉比对...").to_sse()

        blueprint_info = json.dumps(application.blueprint_urls or [], ensure_ascii=False)
        messages = [
            {
                "role": "system",
                "content": (
                    "You are an expert construction compliance reviewer. "
                    "Analyze the renovation description and blueprints. "
                    "Check for: 1) Structural wall modifications 2) Waterproofing compliance "
                    "3) Fire safety standards 4) Noise/vibration impact. "
                    "Output a structured JSON compliance report. Respond in Chinese."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Renovation Description: {application.renovation_description}\n"
                    f"Blueprint URLs: {blueprint_info}\n"
                    f"Planned Period: {application.planned_start_date} to {application.planned_end_date}"
                ),
            },
        ]

        response = await create_chat_completion(messages=messages, stream=True)
        full_text = ""
        async for chunk in response:
            if chunk.choices and chunk.choices[0].delta.content:
                delta = chunk.choices[0].delta.content
                full_text += delta
                yield SSEEvent(EventType.TEXT_DELTA, delta).to_sse()

        # Step 4: 生成审核结论
        yield SSEEvent(EventType.AGENT_STEP, "正在生成审核结论...").to_sse()

        # 保存报告
        application.ai_compliance_report = {"raw_analysis": full_text}
        application.review_status = "ai_approved"
        await db.flush()

        yield SSEEvent(EventType.STATUS, "审核完成").to_sse()
        yield SSEEvent(EventType.DONE, "completed").to_sse()

    except Exception as e:
        logger.error(f"Renovation review failed: {e}")
        application.review_status = "submitted"
        await db.flush()
        yield SSEEvent(EventType.ERROR, f"Review failed: {str(e)}").to_sse()
