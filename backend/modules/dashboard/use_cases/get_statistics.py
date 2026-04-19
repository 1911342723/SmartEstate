"""
获取数据大盘统计数据。
"""

from datetime import datetime, timedelta
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from modules.property.domain.models import Property
from modules.work_order.domain.models import WorkOrder
from modules.financial.domain.models import FinancialLedger
from modules.qa_inspection.domain.models import InspectionTask
from modules.dashboard.schemas import (
    DashboardStatsResponse,
    WorkOrderTrendResponse,
    CategoryDistribution,
    FinancialTrendResponse, OwnerStatsResponse
)
from modules.property.domain.models import Property, OwnerProperty, Owner
from modules.work_order.domain.models import WorkOrder
from modules.billing.domain.models import Bill, Payment


async def get_dashboard_stats(db: AsyncSession, days: int = 30) -> DashboardStatsResponse:
    """
    获取数据大盘统计数据。
    
    Args:
        db: 数据库会话
        days: 统计天数范围
    """
    # 计算日期范围
    today = datetime.now().date()
    start_date = today - timedelta(days=days)
    last_month_start = today - timedelta(days=days * 2)
    
    # 1. 总房产数
    total_properties_result = await db.execute(select(func.count(Property.id)))
    total_properties = total_properties_result.scalar() or 0
    
    # 上月房产数（用于计算增长率）
    last_month_properties_result = await db.execute(
        select(func.count(Property.id)).where(Property.created_at < start_date)
    )
    last_month_properties = last_month_properties_result.scalar() or 0
    
    # 2. 进行中工单
    active_orders_result = await db.execute(
        select(func.count(WorkOrder.id)).where(WorkOrder.status == 'in_progress')
    )
    active_work_orders = active_orders_result.scalar() or 0
    
    # 3. 今日完成工单
    completed_today_result = await db.execute(
        select(func.count(WorkOrder.id)).where(
            and_(
                WorkOrder.status == 'completed',
                func.date(WorkOrder.updated_at) == today
            )
        )
    )
    completed_today = completed_today_result.scalar() or 0
    
    # 4. 待处理工单
    urgent_orders_result = await db.execute(
        select(func.count(WorkOrder.id)).where(WorkOrder.status == 'pending')
    )
    urgent_orders = urgent_orders_result.scalar() or 0
    
    # 当前周期工单数
    current_orders_result = await db.execute(
        select(func.count(WorkOrder.id)).where(WorkOrder.created_at >= start_date)
    )
    current_orders = current_orders_result.scalar() or 0
    
    # 上个周期工单数
    last_period_orders_result = await db.execute(
        select(func.count(WorkOrder.id)).where(
            and_(
                WorkOrder.created_at >= last_month_start,
                WorkOrder.created_at < start_date
            )
        )
    )
    last_period_orders = last_period_orders_result.scalar() or 1  # 避免除零
    
    # 5. 财务流水总数
    total_ledger_result = await db.execute(select(func.count(FinancialLedger.id)))
    total_ledger_entries = total_ledger_result.scalar() or 0
    
    # 6. 总收入（借方账户包含"收入"、"应收"等关键词，或贷方为现金/银行）
    # 简化处理：统计所有流水的金额作为收入
    total_revenue_result = await db.execute(
        select(func.sum(FinancialLedger.amount)).where(
            and_(
                or_(
                    FinancialLedger.credit_account.like('%现金%'),
                    FinancialLedger.credit_account.like('%银行%'),
                    FinancialLedger.debit_account.like('%收入%'),
                    FinancialLedger.category.in_(['物业费', '租金', '停车费', '其他收入'])
                ),
                FinancialLedger.created_at >= start_date
            )
        )
    )
    total_revenue = float(total_revenue_result.scalar() or 0)
    
    # 7. 总支出（借方账户包含"费用"、"成本"等关键词）
    total_expense_result = await db.execute(
        select(func.sum(FinancialLedger.amount)).where(
            and_(
                or_(
                    FinancialLedger.debit_account.like('%费用%'),
                    FinancialLedger.debit_account.like('%成本%'),
                    FinancialLedger.category.in_(['维修费', '人工费', '水电费', '其他支出'])
                ),
                FinancialLedger.created_at >= start_date
            )
        )
    )
    total_expense = float(total_expense_result.scalar() or 0)
    
    # 8. 质检次数
    total_inspections_result = await db.execute(select(func.count(InspectionTask.id)))
    total_inspections = total_inspections_result.scalar() or 0
    
    # 9. 计算增长率
    property_growth = 0.0
    if last_month_properties > 0:
        property_growth = ((total_properties - last_month_properties) / last_month_properties) * 100
    
    order_growth = 0.0
    if last_period_orders > 0:
        order_growth = ((current_orders - last_period_orders) / last_period_orders) * 100
    
    return DashboardStatsResponse(
        total_properties=total_properties,
        active_work_orders=active_work_orders,
        completed_today=completed_today,
        urgent_orders=urgent_orders,
        total_ledger_entries=total_ledger_entries,
        total_revenue=total_revenue,
        total_expense=total_expense,
        total_inspections=total_inspections,
        property_growth=round(property_growth, 1),
        order_growth=round(order_growth, 1),
    )


async def get_work_order_trend(db: AsyncSession, days: int = 7) -> WorkOrderTrendResponse:
    """
    获取工单趋势数据（最近N天）。
    """
    dates = []
    new_orders = []
    completed_orders = []
    
    today = datetime.now().date()
    
    for i in range(days - 1, -1, -1):
        date = today - timedelta(days=i)
        dates.append(date.strftime('%m-%d'))
        
        # 新增工单
        new_count_result = await db.execute(
            select(func.count(WorkOrder.id)).where(func.date(WorkOrder.created_at) == date)
        )
        new_orders.append(new_count_result.scalar() or 0)
        
        # 完成工单
        completed_count_result = await db.execute(
            select(func.count(WorkOrder.id)).where(
                and_(
                    WorkOrder.status == 'completed',
                    func.date(WorkOrder.updated_at) == date
                )
            )
        )
        completed_orders.append(completed_count_result.scalar() or 0)
    
    return WorkOrderTrendResponse(
        dates=dates,
        new_orders=new_orders,
        completed_orders=completed_orders,
    )


async def get_order_category_distribution(db: AsyncSession) -> list[CategoryDistribution]:
    """
    获取工单分类分布。
    """
    result = await db.execute(
        select(
            WorkOrder.fault_category,
            func.count(WorkOrder.id).label('count')
        ).group_by(WorkOrder.fault_category)
    )
    
    distributions = []
    for row in result:
        if row[0]:  # 确保分类不为空
            distributions.append(
                CategoryDistribution(name=row[0], value=row[1])
            )
    
    return distributions


async def get_financial_trend(db: AsyncSession, months: int = 6) -> FinancialTrendResponse:
    """
    获取财务收支趋势（最近N个月）。
    """
    month_labels = []
    income_data = []
    expense_data = []
    
    today = datetime.now()
    
    for i in range(months - 1, -1, -1):
        # 计算月份
        target_month = today.month - i
        target_year = today.year
        
        while target_month <= 0:
            target_month += 12
            target_year -= 1
        
        month_labels.append(f"{target_month}月")
        
        # 该月的开始和结束日期
        month_start = datetime(target_year, target_month, 1)
        if target_month == 12:
            month_end = datetime(target_year + 1, 1, 1)
        else:
            month_end = datetime(target_year, target_month + 1, 1)
        
        # 收入
        income_result = await db.execute(
            select(func.sum(FinancialLedger.amount)).where(
                and_(
                    or_(
                        FinancialLedger.credit_account.like('%现金%'),
                        FinancialLedger.credit_account.like('%银行%'),
                        FinancialLedger.debit_account.like('%收入%'),
                        FinancialLedger.category.in_(['物业费', '租金', '停车费', '其他收入'])
                    ),
                    FinancialLedger.created_at >= month_start,
                    FinancialLedger.created_at < month_end
                )
            )
        )
        income_data.append(float(income_result.scalar() or 0))
        
        # 支出
        expense_result = await db.execute(
            select(func.sum(FinancialLedger.amount)).where(
                and_(
                    or_(
                        FinancialLedger.debit_account.like('%费用%'),
                        FinancialLedger.debit_account.like('%成本%'),
                        FinancialLedger.category.in_(['维修费', '人工费', '水电费', '其他支出'])
                    ),
                    FinancialLedger.created_at >= month_start,
                    FinancialLedger.created_at < month_end
                )
            )
        )
        expense_data.append(float(expense_result.scalar() or 0))
    
    return FinancialTrendResponse(
        months=month_labels,
        income=income_data,
        expense=expense_data,
    )


async def get_owner_stats(db: AsyncSession, user_id: str) -> OwnerStatsResponse:
    """获取业主个人统计数据。"""
    # 查找关联的 owner
    owner_stmt = select(Owner).where(Owner.user_id == user_id)
    owner_res = await db.execute(owner_stmt)
    owner = owner_res.scalar_one_or_none()

    property_count = 0
    repair_count = 0
    unpaid_bills = 0

    # 如果绑定了业主身份
    if owner:
        # 1. 房产数量
        prop_stmt = select(func.count(OwnerProperty.id)).where(OwnerProperty.owner_id == owner.id)
        prop_count_res = await db.execute(prop_stmt)
        property_count = prop_count_res.scalar() or 0

        # 2. 待缴费账单数量
        bill_stmt = select(func.count(Bill.id)).where(
            and_(
                Bill.owner_id == owner.id,
                Bill.status.in_(["pending", "partial_paid", "overdue"])
            )
        )
        bill_count_res = await db.execute(bill_stmt)
        unpaid_bills = bill_count_res.scalar() or 0

    # 3. 报修记录数量 (按用户报修统计)
    repair_stmt = select(func.count(WorkOrder.id)).where(WorkOrder.reporter_id == user_id)
    repair_count_res = await db.execute(repair_stmt)
    repair_count = repair_count_res.scalar() or 0

    return OwnerStatsResponse(
        property_count=property_count,
        repair_count=repair_count,
        unpaid_bills=unpaid_bills,
    )
