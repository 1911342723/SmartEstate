"""
保洁质量评估 AI 技能。
对保洁人员上传的打卡照片进行 AI 评分。
"""

import json
import logging
from typing import AsyncGenerator

from modules.skills.common.base_skill import BaseSkill
from infrastructure.ai_client import get_ai_client

logger = logging.getLogger(__name__)


class CleaningAssessmentSkill(BaseSkill):
    """保洁评估技能。"""

    skill_name = "cleaning_assessment"
    description = "对保洁打卡照片进行质量评分和扣分原因分析"

    ASSESSMENT_PROMPT = """你是物业管理的保洁质量评估专家。请根据提供的保洁区域照片进行评分。

评分标准(5分制):
- 5分: 地面光洁无污渍，垃圾桶清空，公共设施无灰尘
- 4分: 整体整洁，有轻微遗漏(如角落灰尘)
- 3分: 基本合格，有明显遗漏但不影响使用
- 2分: 不合格，有明显垃圾或污渍未清理
- 1分: 严重不合格，大面积脏乱

照片URL: {image_url}
区域类型: {area_type}
打卡时间: {check_time}

请输出JSON格式:
{{
  "score": 1-5,
  "deduction_reasons": ["扣分原因1", "扣分原因2"],
  "suggestions": ["改进建议1"],
  "summary": "总体评价"
}}"""

    async def evaluate(
        self,
        image_url: str,
        area_type: str = "public_area",
        check_time: str = "",
    ) -> dict:
        """执行保洁评估。"""
        client = get_ai_client()

        messages = [
            {"role": "system", "content": "你是物业保洁质量评估专家。"},
            {"role": "user", "content": [
                {"type": "text", "text": self.ASSESSMENT_PROMPT.format(
                    image_url=image_url,
                    area_type=area_type,
                    check_time=check_time,
                )},
                {"type": "image_url", "image_url": {"url": image_url}},
            ]},
        ]

        try:
            response = await client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                temperature=0.1,
                response_format={"type": "json_object"},
            )
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            logger.error(f"Cleaning assessment error: {e}")
            return {"score": 3, "deduction_reasons": [], "suggestions": [], "summary": f"评估异常: {e}"}
