"""
装修审图 AI 技能。
解析装修图纸，比对建筑结构，检测承重墙拆改等违规。
"""

import logging
from typing import AsyncGenerator

from modules.skills.common.base_skill import BaseSkill
from infrastructure.ai_client import get_ai_client

logger = logging.getLogger(__name__)


class RenovationReviewSkill(BaseSkill):
    """装修审图技能。"""

    skill_name = "renovation_review"
    description = "解析装修图纸，检测承重墙拆改、管道改动等违规行为"

    REVIEW_PROMPT = """你是一位资深建筑结构审查专家。请根据以下装修图纸，进行合规性审查。

审查要点:
1. 承重墙/承重柱是否被拆改
2. 管道线路改动是否合规
3. 消防疏散通道是否被阻挡
4. 建筑外立面是否被改变
5. 阳台承重是否超标

图纸URL: {{ blueprint_urls }}
原始户型图URL: {{ floor_plan_url }}
装修描述: {{ description }}

请输出JSON格式的审查报告:
{
  "compliance": true/false,
  "risk_level": "low/medium/high/critical",
  "violations": [
    {"type": "violation_type", "description": "详细描述", "severity": "low/medium/high"}
  ],
  "suggestions": ["改进建议"],
  "summary": "总体评价"
}"""

    async def execute_stream(
        self,
        blueprint_urls: list[str],
        floor_plan_url: str | None = None,
        description: str = "",
    ) -> AsyncGenerator[str, None]:
        """流式执行审图分析。"""
        client = get_ai_client()

        messages = [
            {"role": "system", "content": "你是一位资深建筑结构审查专家，负责审核装修图纸的合规性。"},
            {"role": "user", "content": self.REVIEW_PROMPT.replace(
                "{{ blueprint_urls }}", str(blueprint_urls)
            ).replace(
                "{{ floor_plan_url }}", floor_plan_url or "无"
            ).replace(
                "{{ description }}", description
            )},
        ]

        yield "data: {\"type\": \"status\", \"content\": \"开始解析装修图纸...\"}\n\n"

        try:
            stream = await client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                stream=True,
                temperature=0.1,
            )

            yield "data: {\"type\": \"status\", \"content\": \"正在进行合规性审查...\"}\n\n"

            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    import json
                    yield f"data: {json.dumps({'type': 'content', 'content': content}, ensure_ascii=False)}\n\n"

            yield "data: {\"type\": \"status\", \"content\": \"审查完成\"}\n\n"
            yield "data: [DONE]\n\n"

        except Exception as e:
            logger.error(f"Renovation review error: {e}")
            import json
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)}, ensure_ascii=False)}\n\n"
