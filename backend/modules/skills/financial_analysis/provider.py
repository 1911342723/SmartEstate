"""
财务对账 AI 技能。
生成图文并茂的收支分析报告。
"""

import json
import logging
from typing import AsyncGenerator

from modules.skills.common.base_skill import BaseSkill
from infrastructure.ai_client import get_ai_client

logger = logging.getLogger(__name__)


class FinancialAnalysisSkill(BaseSkill):
    """财务分析技能。"""

    skill_name = "financial_analysis"
    description = "分析财务流水数据，生成图文报告"

    ANALYSIS_PROMPT = """你是物业财务分析专家。请根据以下财务数据生成收支分析报告。

分析维度:
1. 总收入/总支出/净利润
2. 各类收费项占比
3. 欠费分析(按楼栋/户型)
4. 公摊水电分析
5. 同比/环比变化趋势

财务数据:
{financial_data}

分析周期: {period}

请生成 Markdown 格式的分析报告，包含:
1. 数据概览表格
2. 关键指标
3. 异常项预警
4. 优化建议
5. 图表配置(输出为JSON，前端渲染)"""

    async def analyze_stream(
        self, financial_data: str, period: str = "monthly"
    ) -> AsyncGenerator[str, None]:
        """流式生成财务分析报告。"""
        client = get_ai_client()

        messages = [
            {"role": "system", "content": "你是物业财务分析专家，擅长生成详细的财务报告。"},
            {"role": "user", "content": self.ANALYSIS_PROMPT.format(
                financial_data=financial_data, period=period,
            )},
        ]

        yield f"data: {json.dumps({'type': 'status', 'content': '正在分析财务数据...'}, ensure_ascii=False)}\n\n"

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
            logger.error(f"Financial analysis error: {e}")
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)}, ensure_ascii=False)}\n\n"
