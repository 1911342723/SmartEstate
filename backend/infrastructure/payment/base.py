"""
支付网关抽象基类。
所有第三方支付对接必须实现此接口。
"""

from abc import ABC, abstractmethod
from decimal import Decimal
from dataclasses import dataclass


@dataclass
class PaymentOrder:
    """支付订单数据。"""
    order_no: str
    amount: Decimal
    description: str
    bill_id: str
    owner_id: str


@dataclass
class PaymentResult:
    """支付结果。"""
    success: bool
    transaction_id: str | None = None
    error_message: str | None = None
    raw_response: dict | None = None


class PaymentGateway(ABC):
    """支付网关抽象接口。"""

    @abstractmethod
    async def create_order(self, order: PaymentOrder) -> dict:
        """
        创建支付订单。
        返回: 包含支付页面URL或小程序调起参数的 dict。
        """
        ...

    @abstractmethod
    async def query_order(self, order_no: str) -> PaymentResult:
        """查询订单支付状态。"""
        ...

    @abstractmethod
    async def handle_callback(self, raw_data: bytes) -> PaymentResult:
        """
        处理支付回调通知。
        raw_data: 支付平台推送的原始数据。
        """
        ...

    @abstractmethod
    async def refund(self, order_no: str, amount: Decimal, reason: str) -> PaymentResult:
        """发起退款。"""
        ...
