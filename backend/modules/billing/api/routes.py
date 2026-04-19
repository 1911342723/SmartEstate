"""
收费管理模块 API 路由。
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from shared.auth import get_current_user
from shared.permissions import require_management, require_staff
from modules.billing.schemas import (
    ChargeItemCreate, ChargeItemUpdate, ChargeItemResponse, ChargeItemListResponse,
    ChargingRuleCreate, ChargingRuleResponse,
    LateFeeRuleCreate, LateFeeRuleResponse,
    BillGenerateRequest, BillResponse, BillListResponse,
    PaymentCreate, PaymentResponse, PaymentListResponse,
    PrepaidDepositRequest, PrepaidAccountResponse,
)
from modules.billing.use_cases.manage_charge import (
    create_charge_item, list_charge_items, update_charge_item,
    create_charging_rule, list_charging_rules,
    create_late_fee_rule, list_late_fee_rules,
)
from modules.billing.use_cases.manage_bill import (
    generate_bills, list_bills, get_bill,
    create_payment, list_payments,
    deposit_prepaid, get_prepaid_account,
)

router = APIRouter()


# ===== 收费项目 =====

@router.post("/charge-items", response_model=ChargeItemResponse, status_code=201)
async def api_create_charge_item(
    data: ChargeItemCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """创建收费项目。"""
    return await create_charge_item(db, data)


@router.get("/charge-items", response_model=ChargeItemListResponse)
async def api_list_charge_items(
    category: str | None = None,
    community_id: str | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """收费项目列表。"""
    return await list_charge_items(db, category=category, community_id=community_id, page=page, size=size)


@router.patch("/charge-items/{item_id}", response_model=ChargeItemResponse)
async def api_update_charge_item(
    item_id: str,
    data: ChargeItemUpdate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """更新收费项目。"""
    return await update_charge_item(db, item_id, data)


# ===== 计费规则 =====

@router.post("/charging-rules", response_model=ChargingRuleResponse, status_code=201)
async def api_create_charging_rule(
    data: ChargingRuleCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """创建计费规则。"""
    return await create_charging_rule(db, data)


@router.get("/charging-rules/{charge_item_id}", response_model=list[ChargingRuleResponse])
async def api_list_charging_rules(
    charge_item_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取收费项目的计费规则列表。"""
    return await list_charging_rules(db, charge_item_id)


# ===== 滞纳金规则 =====

@router.post("/late-fee-rules", response_model=LateFeeRuleResponse, status_code=201)
async def api_create_late_fee_rule(
    data: LateFeeRuleCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """创建滞纳金规则。"""
    return await create_late_fee_rule(db, data)


@router.get("/late-fee-rules", response_model=list[LateFeeRuleResponse])
async def api_list_late_fee_rules(
    community_id: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """滞纳金规则列表。"""
    return await list_late_fee_rules(db, community_id)


# ===== 账单 =====

@router.post("/bills/generate")
async def api_generate_bills(
    request: BillGenerateRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """批量生成账单(幂等)。"""
    return await generate_bills(db, request)


@router.get("/bills", response_model=BillListResponse)
async def api_list_bills(
    status: str | None = None,
    property_id: str | None = None,
    community_id: str | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """账单列表。"""
    return await list_bills(
        db, status_filter=status, property_id=property_id,
        community_id=community_id, page=page, size=size,
    )


@router.get("/bills/{bill_id}", response_model=BillResponse)
async def api_get_bill(
    bill_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取账单详情。"""
    return await get_bill(db, bill_id)


# ===== 支付 =====

@router.post("/payments", response_model=PaymentResponse, status_code=201)
async def api_create_payment(
    data: PaymentCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """创建支付记录(幂等)。"""
    return await create_payment(db, data, operator_id=user["user_id"])


@router.get("/payments", response_model=PaymentListResponse)
async def api_list_payments(
    bill_id: str | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """支付记录列表。"""
    return await list_payments(db, bill_id=bill_id, page=page, size=size)


# ===== 预存 =====

@router.post("/prepaid/deposit", response_model=PrepaidAccountResponse)
async def api_deposit_prepaid(
    data: PrepaidDepositRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """预存充值。"""
    return await deposit_prepaid(db, data)


@router.get("/prepaid/{owner_id}", response_model=PrepaidAccountResponse)
async def api_get_prepaid(
    owner_id: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """查询预存余额。"""
    account = await get_prepaid_account(db, owner_id)
    if not account:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="预存账户不存在")
    return account
