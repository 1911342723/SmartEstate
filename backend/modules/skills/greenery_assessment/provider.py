"""
绿化养护评估 AI 技能。
"""

import json
import logging

from modules.skills.common.base_skill import BaseSkill
from infrastructure.ai_client import get_ai_client

logger = logging.getLogger(__name__)


class GreeneryAssessmentSkill(BaseSkill):
    """绿化评估技能。"""

    skill_name = "greenery_assessment"
    description = "评估绿化养护质量，提供改进建议"

    ASSESSMENT_PROMPT = """你是园林绿化养护专家。请根据提供的绿化区域照片进行健康度评估。

评估维度:
1. 植被覆盖率和生长状况
2. 修剪整齐度
3. 病虫害迹象
4. 浇水/施肥状况
5. 杂草控制

照片URL: {image_url}
区域名称: {area_name}
养护季节: {season}

请输出JSON格式:
{{
  "score": 1-5,
  "health_status": "healthy/fair/poor",
  "issues": ["问题1", "问题2"],
  "suggestions": ["建议1", "建议2"],
  "next_maintenance": "下次养护建议",
  "summary": "总体评价"
}}"""

    async def evaluate(
        self, image_url: str, area_name: str = "", season: str = "spring"
    ) -> dict:
        """执行绿化评估。"""
        client = get_ai_client()

        messages = [
            {"role": "system", "content": "你是园林绿化养护专家。"},
            {"role": "user", "content": [
                {"type": "text", "text": self.ASSESSMENT_PROMPT.format(
                    image_url=image_url, area_name=area_name, season=season,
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
            return json.loads(response.choices[0].message.content)
        except Exception as e:
            logger.error(f"Greenery assessment error: {e}")
            return {"score": 3, "health_status": "fair", "issues": [], "suggestions": [], "summary": f"评估异常: {e}"}
