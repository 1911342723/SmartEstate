"""
支付宝支付网关实现(占位)。
"""

import logging
from decimal import Decimal

from infrastructure.payment.base import PaymentGateway, PaymentOrder, PaymentResult

logger = logging.getLogger(__name__)


class AlipayGateway(PaymentGateway):
    """支付宝支付网关。"""

    def __init__(self, app_id: str = "", private_key: str = "", alipay_public_key: str = ""):
        self.app_id = app_id
        self.private_key = private_key
        self.alipay_public_key = alipay_public_key

    async def create_order(self, order: PaymentOrder) -> dict:
        logger.info(f"[Alipay] Creating order: {order.order_no}")
        # TODO: 调用支付宝当面付/手机网站支付 API
        return {"trade_no": "alipay_placeholder", "pay_url": f"https://openapi.alipay.com/gateway.do?out_trade_no={order.order_no}"}

    async def query_order(self, order_no: str) -> PaymentResult:
        logger.info(f"[Alipay] Querying order: {order_no}")
        return PaymentResult(success=False, error_message="支付宝未配置")

    async def handle_callback(self, raw_data: bytes) -> PaymentResult:
        logger.info(f"[Alipay] Handling callback, data length: {len(raw_data)}")
        return PaymentResult(success=False, error_message="支付宝未配置")

    async def refund(self, order_no: str, amount: Decimal, reason: str) -> PaymentResult:
        logger.info(f"[Alipay] Refund: {order_no}, amount: {amount}")
        return PaymentResult(success=False, error_message="支付宝未配置")
