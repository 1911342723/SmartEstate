"""
车牌识别设备对接实现(占位)。
"""

import logging

from infrastructure.hardware.base import HardwareGateway, DeviceStatus, CommandResult

logger = logging.getLogger(__name__)


class PlateReaderGateway(HardwareGateway):
    """车牌识别设备网关。"""

    async def open_door(self, device_id: str, *, reason: str = "") -> CommandResult:
        logger.info(f"[PlateReader] Open barrier: {device_id}, reason: {reason}")
        return CommandResult(success=False, message="车牌识别设备未对接")

    async def get_status(self, device_id: str) -> DeviceStatus:
        logger.info(f"[PlateReader] Query status: {device_id}")
        return DeviceStatus(device_id=device_id, is_online=False)

    async def heartbeat(self, device_id: str) -> bool:
        return False
