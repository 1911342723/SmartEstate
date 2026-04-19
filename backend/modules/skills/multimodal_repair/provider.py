"""
多模态报修技能执行器。
接收业主上传的破损图片, 提取结构化数据。
"""

import json
import logging
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from infrastructure.ai_client import create_vision_completion
from modules.skills.common.base_skill import BaseSkill, skill
from modules.skills.multimodal_repair.schemas import RepairInput, RepairOutput

logger = logging.getLogger(__name__)

TEMPLATE_DIR = str(Path(__file__).parent)


@skill("multimodal_repair")
class MultimodalRepairSkill(BaseSkill):
    """多模态报修评估技能。"""

    async def execute(self, input_data: BaseModel, **kwargs) -> Any:
        data = input_data if isinstance(input_data, RepairInput) else RepairInput(**input_data.model_dump())

        prompt = (
            "You are an expert property maintenance assessor. "
            "Analyze this image of property damage and provide a structured assessment. "
            "Return a JSON object with these fields: "
            "fault_category (one of: plumbing, electrical, structural, hvac, elevator, "
            "fire_safety, landscaping, cleaning, security, other), "
            "severity (one of: minor, moderate, severe, critical), "
            "description (detailed description of the damage in Chinese), "
            "required_tools (list of tools/materials needed for repair), "
            "estimated_duration_hours (estimated repair time in hours), "
            "confidence (0.0-1.0 confidence score). "
            "Respond ONLY with valid JSON."
        )

        if data.description:
            prompt += f"\n\nReporter's description: {data.description}"

        response = await create_vision_completion(
            image_url=data.image_url,
            prompt=prompt,
        )

        result_text = response.choices[0].message.content if response.choices else "{}"

        try:
            result_dict = json.loads(result_text)
            return RepairOutput(**result_dict)
        except (json.JSONDecodeError, Exception) as e:
            logger.error(f"Failed to parse repair assessment: {e}")
            return RepairOutput(
                fault_category="other",
                severity="moderate",
                description="Unable to analyze image",
                required_tools=[],
                estimated_duration_hours=2.0,
                confidence=0.0,
            )
