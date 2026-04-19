"""
门禁设备对接实现(占位)。
"""

import logging
from datetime import datetime, timezone

from infrastructure.hardware.base import HardwareGateway, DeviceStatus, CommandResult

logger = logging.getLogger(__name__)


class AccessGateGateway(HardwareGateway):
    """门禁设备网关。"""

    async def open_door(self, device_id: str, *, reason: str = "") -> CommandResult:
        logger.info(f"[AccessGate] Open door: {device_id}, reason: {reason}")
        # TODO: 调用门禁硬件 SDK / HTTP API
        return CommandResult(success=False, message="门禁设备未对接")

    async def get_status(self, device_id: str) -> DeviceStatus:
        logger.info(f"[AccessGate] Query status: {device_id}")
        return DeviceStatus(device_id=device_id, is_online=False)

    async def heartbeat(self, device_id: str) -> bool:
        logger.info(f"[AccessGate] Heartbeat: {device_id}")
        return False
