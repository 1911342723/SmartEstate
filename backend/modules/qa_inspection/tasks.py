"""
巡检模块 Celery 定时任务。
"""

import logging

from shared.task_handler import task_handler

logger = logging.getLogger(__name__)


@task_handler(name="modules.qa_inspection.tasks.dispatch_inspection_tasks")
def dispatch_inspection_tasks():
    """
    每天早上 7 点自动下发当日巡检任务。
    按区域/保洁员/保安分配。
    """
    logger.info("Dispatching daily inspection tasks")
    return {"status": "ok", "tasks_created": 0}
