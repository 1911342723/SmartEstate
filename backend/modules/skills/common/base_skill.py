"""
AI 技能基类。
所有 AI 技能必须继承此基类并注册。
"""

import logging
from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel

logger = logging.getLogger(__name__)

# 全局技能注册表
skill_registry: dict[str, "BaseSkill"] = {}


def skill(name: str):
    """技能注册装饰器。"""
    def decorator(cls):
        instance = cls()
        instance._skill_name = name
        skill_registry[name] = instance
        logger.info(f"Skill registered: {name}")
        return cls
    return decorator


class BaseSkill(ABC):
    """
    所有 AI 技能的抽象基类。
    子类必须实现 execute 方法。
    """

    _skill_name: str = ""

    @property
    def name(self) -> str:
        return self._skill_name

    @abstractmethod
    async def execute(self, input_data: BaseModel, **kwargs) -> Any:
        """执行技能逻辑。"""
        raise NotImplementedError

    async def validate_input(self, input_data: BaseModel) -> bool:
        """输入校验(子类可覆盖)。"""
        return True

    def __repr__(self) -> str:
        return f"<Skill: {self.name}>"
