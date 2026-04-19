"""
通用 Jinja 模板技能基类。
禁止硬编码 Prompt, 所有系统提示词通过 Jinja 模板解耦。
"""

import logging
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader
from pydantic import BaseModel

from infrastructure.ai_client import create_chat_completion
from modules.skills.common.base_skill import BaseSkill

logger = logging.getLogger(__name__)


class GenericTemplateSkill(BaseSkill):
    """
    通用模板技能基类。
    子类通过构造函数注入 template_dir 和 template_name,
    禁止在子类属性中硬编码 name 或 path。
    """

    def __init__(self, template_dir: str, template_name: str = "prompt.j2") -> None:
        self._template_dir = template_dir
        self._template_name = template_name
        self._jinja_env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=False,
        )

    def render_prompt(self, **context) -> str:
        """渲染 Jinja 模板为最终 Prompt。"""
        template = self._jinja_env.get_template(self._template_name)
        return template.render(**context)

    async def execute(self, input_data: BaseModel, **kwargs) -> Any:
        """默认执行: 渲染模板 -> 调用 LLM。"""
        prompt = self.render_prompt(**input_data.model_dump(), **kwargs)
        messages = [
            {"role": "system", "content": prompt},
            {"role": "user", "content": kwargs.get("user_message", "")},
        ]
        response = await create_chat_completion(messages=messages)
        return response.choices[0].message.content if response.choices else ""
