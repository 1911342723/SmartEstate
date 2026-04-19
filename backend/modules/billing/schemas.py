"""
收费模块 Pydantic Schema。
"""

from datetime import datetime, date
from decimal import Decimal
from pydantic import BaseModel, Field


# ---------- 收费项目 ----------

class ChargeItemCreate(BaseModel):
    name: str = Field(..., max_length=64)
    code: str = Field(..., max_length=32)
    category: str = Field(..., max_length=32)
    community_id: str | None = None
    description: str | None = None


class ChargeItemUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    description: str | None = None
    is_active: bool | None = None


class ChargeItemResponse(BaseModel):
    id: str
    name: str
    code: str
    category: str
    community_id: str | None
    description: str | None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class ChargeItemListResponse(BaseModel):
    items: list[ChargeItemResponse]
    total: int


# ---------- 计费规则 ----------

class ChargingRuleCreate(BaseModel):
    charge_item_id: str
    billing_method: str = Field(..., pattern=r"^(by_area|by_unit|by_meter|fixed)$")
    unit_price: Decimal = Field(..., gt=0)
    billing_cycle: str = Field(default="monthly", pattern=r"^(monthly|quarterly|yearly|one_time)$")
    rule_config: dict | None = None
    effective_from: date
    effective_to: date | None = None


class ChargingRuleResponse(BaseModel):
    id: str
    charge_item_id: str
    billing_method: str
    unit_price: Decimal
    billing_cycle: str
    rule_config: dict | None
    effective_from: date
    effective_to: date | None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------- 滞纳金规则 ----------

class LateFeeRuleCreate(BaseModel):
    name: str = Field(..., max_length=64)
    community_id: str | None = None
    calculation_method: str = Field(default="daily", pattern=r"^(daily|monthly)$")
    rate: Decimal = Field(..., gt=0)
    max_rate: Decimal | None = None
    grace_days: int = Field(default=0, ge=0)
    exemption_rules: dict | None = None


class LateFeeRuleResponse(BaseModel):
    id: str
    name: str
    community_id: str | None
    calculation_method: str
    rate: Decimal
    max_rate: Decimal | None
    grace_days: int
    exemption_rules: dict | None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------- 账单 ----------

class BillResponse(BaseModel):
    id: str
    bill_number: str
    community_id: str | None
    property_id: str
    owner_id: str | None
    billing_period_start: date
    billing_period_end: date
    total_amount: Decimal
    paid_amount: Decimal
    late_fee: Decimal
    discount_amount: Decimal
    status: str
    due_date: date
    created_at: datetime
    items: list["BillItemResponse"] = []

    model_config = {"from_attributes": True}


class BillItemResponse(BaseModel):
    id: str
    item_name: str
    quantity: Decimal
    unit_price: Decimal
    amount: Decimal
    remark: str | None

    model_config = {"from_attributes": True}


class BillListResponse(BaseModel):
    items: list[BillResponse]
    total: int


class BillGenerateRequest(BaseModel):
    """批量生成账单请求。"""
    community_id: str | None = None
    property_id: str | None = None
    billing_period_start: date
    billing_period_end: date
    due_date: date


# ---------- 支付 ----------

class PaymentCreate(BaseModel):
    bill_id: str
    payment_method: str = Field(..., pattern=r"^(wechat|alipay|bank_card|cash|prepaid)$")
    amount: Decimal = Field(..., gt=0)
    transaction_id: str | None = None
    receipt_url: str | None = None
    remark: str | None = None


class PaymentResponse(BaseModel):
    id: str
    payment_number: str
    bill_id: str
    payment_method: str
    amount: Decimal
    status: str
    transaction_id: str | None
    receipt_url: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class PaymentListResponse(BaseModel):
    items: list[PaymentResponse]
    total: int


# ---------- 预存账户 ----------

class PrepaidDepositRequest(BaseModel):
    owner_id: str
    amount: Decimal = Field(..., gt=0)
    remark: str | None = None


class PrepaidAccountResponse(BaseModel):
    id: str
    owner_id: str
    balance: Decimal
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
