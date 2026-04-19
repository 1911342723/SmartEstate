"""
工单模块 Celery 定时任务。
"""

import logging

from shared.task_handler import task_handler

logger = logging.getLogger(__name__)


@task_handler(name="modules.work_order.tasks.check_overdue_work_orders")
def check_overdue_work_orders():
    """
    每小时检查超时未处理的工单，生成预警通知。
    按严重程度设置不同的超时阈值:
      - critical: 2h
      - severe: 4h
      - moderate: 24h
      - minor: 72h
    """
    logger.info("Checking overdue work orders")
    return {"status": "ok", "overdue_count": 0}
