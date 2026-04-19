"""
硬件对接抽象基类。
门禁、车牌识别、智能锁等硬件设备的统一接口。
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime


@dataclass
class DeviceStatus:
    """设备状态。"""
    device_id: str
    is_online: bool
    last_heartbeat: datetime | None = None
    firmware_version: str | None = None
    extra: dict | None = None


@dataclass
class CommandResult:
    """指令执行结果。"""
    success: bool
    message: str = ""
    raw_response: dict | None = None


class HardwareGateway(ABC):
    """硬件设备接口抽象基类。"""

    @abstractmethod
    async def open_door(self, device_id: str, *, reason: str = "") -> CommandResult:
        """远程开门指令。"""
        ...

    @abstractmethod
    async def get_status(self, device_id: str) -> DeviceStatus:
        """查询设备状态。"""
        ...

    @abstractmethod
    async def heartbeat(self, device_id: str) -> bool:
        """设备心跳检测。"""
        ...
