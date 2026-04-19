"""
硬件设备网关工厂。
"""

from infrastructure.hardware.base import HardwareGateway
from infrastructure.hardware.access_gate import AccessGateGateway
from infrastructure.hardware.plate_reader import PlateReaderGateway


def get_hardware_gateway(device_type: str = "access_gate") -> HardwareGateway:
    """根据设备类型获取对应网关实例。"""
    if device_type == "access_gate":
        return AccessGateGateway()
    elif device_type == "plate_reader":
        return PlateReaderGateway()
    raise ValueError(f"Unsupported device type: {device_type}")
