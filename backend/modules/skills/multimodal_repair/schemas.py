"""
多模态报修技能 Pydantic Schema。
"""

from pydantic import BaseModel, Field


class RepairInput(BaseModel):
    image_url: str
    description: str = Field(default="")
    property_id: str | None = None


class RepairOutput(BaseModel):
    fault_category: str
    severity: str
    description: str
    required_tools: list[str]
    estimated_duration_hours: float
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
