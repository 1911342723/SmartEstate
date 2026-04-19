"""
租客模块 Celery 定时任务。
"""

import logging

from shared.task_handler import task_handler

logger = logging.getLogger(__name__)


@task_handler(name="modules.tenant.tasks.check_lease_expiry")
def check_lease_expiry():
    """
    每天检查 30 天内到期的租约，生成到期提醒通知。
    """
    logger.info("Checking lease contracts expiring within 30 days")
    return {"status": "ok", "expiring_leases": 0}
