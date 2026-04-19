"""
批量舆情分析流式处理。
"""

import logging
from collections.abc import AsyncGenerator

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.ai_client import create_chat_completion
from infrastructure.event_bus import EventBus, EventType, SSEEvent
from modules.sentiment.domain.models import SentimentLog, SentimentAlert

logger = logging.getLogger(__name__)


async def batch_analyze_stream(
    db: AsyncSession,
    event_bus: EventBus,
) -> AsyncGenerator[str, None]:
    """批量舆情聚类分析(透明化流式输出)。"""
    try:
        yield SSEEvent(EventType.AGENT_STEP, "正在收集近1小时的负面舆情...").to_sse()

        stmt = (
            select(SentimentLog)
            .where(SentimentLog.sentiment_level.in_(["negative", "critical"]))
            .order_by(SentimentLog.created_at.desc())
            .limit(50)
        )
        result = await db.execute(stmt)
        negative_logs = result.scalars().all()

        if not negative_logs:
            yield SSEEvent(EventType.STATUS, "No negative sentiments found").to_sse()
            yield SSEEvent(EventType.DONE, "completed").to_sse()
            return

        yield SSEEvent(
            EventType.AGENT_STEP,
            f"共发现 {len(negative_logs)} 条负面舆情, 正在聚类分析...",
        ).to_sse()

        texts = "\n---\n".join([log.original_text for log in negative_logs])
        messages = [
            {
                "role": "system",
                "content": (
                    "Analyze the following community complaint texts. "
                    "Cluster them by topic. For each cluster, provide: "
                    "topic name, count, average sentiment, key complaints. "
                    "If any topic has >5 complaints, draft a response letter. "
                    "Respond in Chinese."
                ),
            },
            {"role": "user", "content": texts},
        ]

        yield SSEEvent(EventType.AGENT_STEP, "正在进行主题聚类和趋势分析...").to_sse()

        response = await create_chat_completion(messages=messages, stream=True)
        async for chunk in response:
            if chunk.choices and chunk.choices[0].delta.content:
                yield SSEEvent(EventType.TEXT_DELTA, chunk.choices[0].delta.content).to_sse()

        yield SSEEvent(EventType.DONE, "completed").to_sse()

    except Exception as e:
        logger.error(f"Batch sentiment analysis failed: {e}")
        yield SSEEvent(EventType.ERROR, str(e)).to_sse()
