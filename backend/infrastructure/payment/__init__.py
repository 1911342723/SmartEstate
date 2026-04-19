"""
支付网关工厂。
"""

from infrastructure.payment.base import PaymentGateway
from infrastructure.payment.wechat import WechatPayGateway
from infrastructure.payment.alipay import AlipayGateway


def get_payment_gateway(provider: str = "wechat") -> PaymentGateway:
    """根据支付方式获取对应网关实例。"""
    if provider == "wechat":
        return WechatPayGateway()
    elif provider == "alipay":
        return AlipayGateway()
    raise ValueError(f"Unsupported payment provider: {provider}")
