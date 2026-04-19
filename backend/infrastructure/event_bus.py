"""
SSE EventBus - 统一的实时事件推送系统。
支持多模态事件类型（文本、图表、代码、进度等）。
"""

import asyncio
import json
import logging
from collections.abc import AsyncGenerator
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

logger = logging.getLogger(__name__)


class EventType(str, Enum):
    """SSE 事件类型枚举。"""

    # 文本流
    TEXT_DELTA = "text_delta"
    TEXT_DONE = "text_done"

    # 代码流
    CODE_DELTA = "code_delta"
    CODE_DONE = "code_done"

    # 图表
    IMAGE = "image"
    CHART_CONFIG = "chart_config"

    # Agent 透明化
    AGENT_STEP = "agent_step"
    AGENT_TOOL_CALL = "agent_tool_call"
    AGENT_THINKING = "agent_thinking"

    # 进度与状态
    PROGRESS = "progress"
    STATUS = "status"
    ERROR = "error"
    DONE = "done"


@dataclass
class SSEEvent:
    """SSE 事件数据结构。"""

    event_type: EventType
    data: Any
    metadata: dict = field(default_factory=dict)

    def to_sse(self) -> str:
        """序列化为 SSE 格式字符串。"""
        payload = {
            "type": self.event_type.value,
            "data": self.data,
        }
        if self.metadata:
            payload["metadata"] = self.metadata
        return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


class EventBus:
    """
    事件总线。
    每个请求/任务创建一个独立的 EventBus 实例,
    生产者发布事件, 消费者(SSE端点)订阅事件流。
    """

    def __init__(self) -> None:
        self._queue: asyncio.Queue[SSEEvent | None] = asyncio.Queue()
        self._closed = False

    async def publish(self, event: SSEEvent) -> None:
        """发布事件到队列。"""
        if self._closed:
            logger.warning("EventBus already closed, ignoring event")
            return
        await self._queue.put(event)

    async def publish_text(self, text: str) -> None:
        """快捷方法: 发布文本增量。"""
        await self.publish(SSEEvent(EventType.TEXT_DELTA, text))

    async def publish_agent_step(self, description: str) -> None:
        """快捷方法: 发布 Agent 透明化步骤。"""
        await self.publish(SSEEvent(EventType.AGENT_STEP, description))

    async def publish_chart(self, chart_config: dict) -> None:
        """快捷方法: 发布 ECharts 图表配置。"""
        await self.publish(SSEEvent(EventType.CHART_CONFIG, chart_config))

    async def publish_code(self, code: str, language: str = "python") -> None:
        """快捷方法: 发布代码增量。"""
        await self.publish(SSEEvent(
            EventType.CODE_DELTA,
            code,
            metadata={"language": language},
        ))

    async def publish_error(self, message: str) -> None:
        """快捷方法: 发布错误信息。"""
        await self.publish(SSEEvent(EventType.ERROR, message))

    async def close(self) -> None:
        """关闭事件总线, 发送结束信号。"""
        if not self._closed:
            self._closed = True
            await self._queue.put(SSEEvent(EventType.DONE, "completed"))
            await self._queue.put(None)

    async def subscribe(self) -> AsyncGenerator[str, None]:
        """
        订阅事件流(SSE 消费者)。
        生成 SSE 格式字符串, 包含 keep-alive 心跳。
        """
        while True:
            try:
                event = await asyncio.wait_for(
                    self._queue.get(),
                    timeout=15.0,
                )
            except asyncio.TimeoutError:
                # 发送 keep-alive 心跳, 防止代理超时
                yield ": keep-alive\n\n"
                continue

            if event is None:
                break

            yield event.to_sse()
