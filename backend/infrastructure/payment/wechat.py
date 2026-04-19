"""
微信支付网关实现(占位)。
实际上线时需填入商户号、API密钥等配置。
"""

import logging
from decimal import Decimal

from infrastructure.payment.base import PaymentGateway, PaymentOrder, PaymentResult

logger = logging.getLogger(__name__)


class WechatPayGateway(PaymentGateway):
    """微信支付网关。"""

    def __init__(self, mch_id: str = "", api_key: str = "", app_id: str = ""):
        self.mch_id = mch_id
        self.api_key = api_key
        self.app_id = app_id

    async def create_order(self, order: PaymentOrder) -> dict:
        logger.info(f"[WechatPay] Creating order: {order.order_no}")
        # TODO: 调用微信支付统一下单 API
        return {
            "prepay_id": "wx_placeholder",
            "pay_url": f"weixin://wxpay/bizpayurl?pr={order.order_no}",
        }

    async def query_order(self, order_no: str) -> PaymentResult:
        logger.info(f"[WechatPay] Querying order: {order_no}")
        # TODO: 调用微信支付查单 API
        return PaymentResult(success=False, error_message="微信支付未配置")

    async def handle_callback(self, raw_data: bytes) -> PaymentResult:
        logger.info(f"[WechatPay] Handling callback, data length: {len(raw_data)}")
        # TODO: 验签 + 解析回调数据
        return PaymentResult(success=False, error_message="微信支付未配置")

    async def refund(self, order_no: str, amount: Decimal, reason: str) -> PaymentResult:
        logger.info(f"[WechatPay] Refund: {order_no}, amount: {amount}")
        # TODO: 调用微信退款 API
        return PaymentResult(success=False, error_message="微信支付未配置")
