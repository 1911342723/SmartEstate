"""
舆情 NLP 分析 AI 技能。
分析文本情感倾向和主题聚类。
"""

import json
import logging
from typing import AsyncGenerator

from modules.skills.common.base_skill import BaseSkill
from infrastructure.ai_client import get_ai_client

logger = logging.getLogger(__name__)


class SentimentAnalysisSkill(BaseSkill):
    """舆情分析技能。"""

    skill_name = "sentiment_analysis"
    description = "分析业主文本的情感倾向和主题聚类"

    ANALYSIS_PROMPT = """你是物业舆情分析专家。请分析以下业主反馈文本。

对每条文本进行:
1. 情感评分 (-1.0 到 1.0, 负面到正面)
2. 情感等级 (positive/neutral/negative/critical)
3. 主题分类
4. 关键词提取

文本列表:
{texts}

请输出JSON数组格式:
[
  {{
    "text_index": 0,
    "sentiment_score": -0.5,
    "sentiment_level": "negative",
    "topic": "物业费定价",
    "keywords": ["物业费", "涨价"],
    "summary": "业主对物业费涨价表示不满"
  }}
]"""

    async def analyze_batch(self, texts: list[str]) -> list[dict]:
        """批量分析情感。"""
        client = get_ai_client()

        formatted_texts = "\n".join(
            f"{i}. {text}" for i, text in enumerate(texts)
        )

        messages = [
            {"role": "system", "content": "你是物业舆情分析专家。"},
            {"role": "user", "content": self.ANALYSIS_PROMPT.format(texts=formatted_texts)},
        ]

        try:
            response = await client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                temperature=0.1,
                response_format={"type": "json_object"},
            )
            result = json.loads(response.choices[0].message.content)
            return result if isinstance(result, list) else result.get("results", [])
        except Exception as e:
            logger.error(f"Sentiment analysis error: {e}")
            return []

    async def analyze_stream(self, texts: list[str]) -> AsyncGenerator[str, None]:
        """流式分析舆情。"""
        client = get_ai_client()

        formatted_texts = "\n".join(
            f"{i}. {text}" for i, text in enumerate(texts)
        )

        messages = [
            {"role": "system", "content": "你是物业舆情分析专家，请详细分析每条文本的情感倾向和主题。"},
            {"role": "user", "content": self.ANALYSIS_PROMPT.format(texts=formatted_texts)},
        ]

        yield f"data: {json.dumps({'type': 'status', 'content': f'正在分析 {len(texts)} 条文本...'}, ensure_ascii=False)}\n\n"

        try:
            stream = await client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                stream=True,
                temperature=0.1,
            )

            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    yield f"data: {json.dumps({'type': 'content', 'content': content}, ensure_ascii=False)}\n\n"

            yield f"data: {json.dumps({'type': 'status', 'content': '分析完成'}, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            logger.error(f"Sentiment stream error: {e}")
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)}, ensure_ascii=False)}\n\n"
