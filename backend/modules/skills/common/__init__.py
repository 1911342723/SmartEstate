"""
Skills 通用基类。
"""

from modules.skills.common.base_skill import BaseSkill, skill_registry
from modules.skills.common.generic_template_skill import GenericTemplateSkill

__all__ = ["BaseSkill", "GenericTemplateSkill", "skill_registry"]
