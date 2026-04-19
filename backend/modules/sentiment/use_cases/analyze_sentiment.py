"""
情感分析与日志记录。
"""

import json
import logging

from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.ai_client import create_chat_completion
from modules.sentiment.domain.models import SentimentLog
from modules.sentiment.schemas import SentimentLogCreate, SentimentLogResponse

logger = logging.getLogger(__name__)


async def analyze_and_log(db: AsyncSession, data: SentimentLogCreate) -> SentimentLogResponse:
    """分析单条文本情感并记录到数据库。"""
    messages = [
        {
            "role": "system",
            "content": (
                "Analyze the sentiment of the following text. "
                "Return a JSON object with: "
                "sentiment_score (float, -1.0 to 1.0), "
                "sentiment_level (positive/neutral/negative/critical), "
                "topic (extracted main topic), "
                "keywords (list of key phrases). "
                "Respond ONLY with valid JSON, no other text."
            ),
        },
        {"role": "user", "content": data.original_text},
    ]

    response = await create_chat_completion(messages=messages, temperature=0.1)
    result_text = response.choices[0].message.content if response.choices else "{}"

    try:
        ai_result = json.loads(result_text)
    except json.JSONDecodeError:
        ai_result = {
            "sentiment_score": 0.0,
            "sentiment_level": "neutral",
            "topic": None,
            "keywords": [],
        }

    log = SentimentLog(
        source=data.source,
        source_id=data.source_id,
        original_text=data.original_text,
        sentiment_score=ai_result.get("sentiment_score", 0.0),
        sentiment_level=ai_result.get("sentiment_level", "neutral"),
        extracted_topic=ai_result.get("topic"),
        keywords=ai_result.get("keywords"),
    )
    db.add(log)
    await db.flush()
    return SentimentLogResponse.model_validate(log)
