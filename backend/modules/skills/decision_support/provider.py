"""
AI 辅助决策技能。
基于历史数据生成运营优化建议。
"""

import json
import logging
from typing import AsyncGenerator

from modules.skills.common.base_skill import BaseSkill
from infrastructure.ai_client import get_ai_client

logger = logging.getLogger(__name__)


class DecisionSupportSkill(BaseSkill):
    """AI 决策支持技能。"""

    skill_name = "decision_support"
    description = "基于运营数据生成催缴策略、人员调配等决策建议"

    DECISION_PROMPT = """你是物业运营管理专家。请根据以下运营数据生成优化建议。

分析维度: {dimensions}
时间范围: {time_range}

运营数据:
{operational_data}

请生成以下方面的建议:
1. 催缴策略优化(针对欠费业主的分层策略)
2. 人员调配建议(维修工/保安/保洁的排班优化)
3. 费用优化(哪些支出可以减少)
4. 满意度提升(基于投诉数据的改进方案)
5. 风险预警(可能出现的问题)

请用 Markdown 格式输出，条理清晰，数据驱动。"""

    async def generate_advice_stream(
        self,
        operational_data: str,
        dimensions: str = "全维度",
        time_range: str = "近30天",
    ) -> AsyncGenerator[str, None]:
        """流式生成决策建议。"""
        client = get_ai_client()

        messages = [
            {"role": "system", "content": "你是资深物业运营管理专家，擅长数据驱动的决策分析。"},
            {"role": "user", "content": self.DECISION_PROMPT.format(
                dimensions=dimensions,
                time_range=time_range,
                operational_data=operational_data,
            )},
        ]

        yield f"data: {json.dumps({'type': 'status', 'content': '正在分析运营数据...'}, ensure_ascii=False)}\n\n"

        try:
            stream = await client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                stream=True,
                temperature=0.3,
            )

            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    yield f"data: {json.dumps({'type': 'content', 'content': content}, ensure_ascii=False)}\n\n"

            yield f"data: {json.dumps({'type': 'status', 'content': '分析完成'}, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            logger.error(f"Decision support error: {e}")
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)}, ensure_ascii=False)}\n\n"
