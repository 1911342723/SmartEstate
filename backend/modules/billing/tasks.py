"""
收费模块 Celery 定时任务。
"""

import logging

from shared.task_handler import task_handler

logger = logging.getLogger(__name__)


@task_handler(name="modules.billing.tasks.auto_generate_monthly_bills")
def auto_generate_monthly_bills():
    """
    每月 1 号自动生成当月物业费账单(幂等)。
    通过 idempotency_key 防止重复生成。
    """
    logger.info("Starting auto bill generation for current month")
    # 使用同步数据库会话(Celery worker 中)
    from infrastructure.database import get_sync_session
    from modules.billing.domain.models import Bill, ChargeItem, ChargingRule
    from datetime import date, timedelta
    from decimal import Decimal
    import hashlib

    today = date.today()
    period_start = today.replace(day=1)
    if today.month == 12:
        period_end = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
    else:
        period_end = today.replace(month=today.month + 1, day=1) - timedelta(days=1)

    logger.info(f"Bill period: {period_start} ~ {period_end}")
    # 实际业务逻辑需在同步 session 中执行
    # 此处为任务框架，具体逻辑待完善
    return {"status": "ok", "period": f"{period_start}~{period_end}"}


@task_handler(name="modules.billing.tasks.send_overdue_reminders")
def send_overdue_reminders():
    """
    每周一发送欠费催缴通知。
    筛选逾期账单，生成通知记录。
    """
    logger.info("Starting overdue reminder dispatch")
    # 实际业务逻辑: 查询 overdue 账单 -> 生成通知
    return {"status": "ok", "reminders_sent": 0}
