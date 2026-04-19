"""
异步任务装饰器。
所有 Celery 异步任务必须使用这些装饰器注册。
"""

import functools
import logging
from typing import Any, Callable

from celery import Celery

from app.core.settings import settings

from celery.schedules import crontab

logger = logging.getLogger(__name__)

# Celery 应用实例
celery_app = Celery(
    "smart_estate",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    # Beat 定时任务调度
    beat_schedule={
        "auto-generate-monthly-bills": {
            "task": "modules.billing.tasks.auto_generate_monthly_bills",
            "schedule": crontab(hour=0, minute=0, day_of_month=1),
        },
        "check-lease-expiry": {
            "task": "modules.tenant.tasks.check_lease_expiry",
            "schedule": crontab(hour=9, minute=0),
        },
        "dispatch-inspection-tasks": {
            "task": "modules.qa_inspection.tasks.dispatch_inspection_tasks",
            "schedule": crontab(hour=7, minute=0),
        },
        "check-overdue-work-orders": {
            "task": "modules.work_order.tasks.check_overdue_work_orders",
            "schedule": 3600.0,
        },
        "send-overdue-reminders": {
            "task": "modules.billing.tasks.send_overdue_reminders",
            "schedule": crontab(hour=10, minute=0, day_of_week=1),
        },
    },
)


def task_handler(
    name: str | None = None,
    max_retries: int = 3,
    default_retry_delay: int = 60,
) -> Callable:
    """
    标准异步任务装饰器。
    用于耗时操作: 文件处理、AI分析、推送通知等。

    使用方式:
        @task_handler(name="process_repair_image")
        def process_repair_image(image_url: str) -> dict:
            ...
    """
    def decorator(func: Callable) -> Any:
        @celery_app.task(
            name=name or f"{func.__module__}.{func.__name__}",
            bind=True,
            max_retries=max_retries,
            default_retry_delay=default_retry_delay,
        )
        @functools.wraps(func)
        def wrapper(self, *args, **kwargs):
            task_name = name or func.__name__
            logger.info(f"Task started: {task_name}")
            try:
                result = func(*args, **kwargs)
                logger.info(f"Task completed: {task_name}")
                return result
            except Exception as exc:
                logger.error(f"Task failed: {task_name}, error: {exc}")
                raise self.retry(exc=exc)

        return wrapper
    return decorator


def rpc_task_handler(
    name: str | None = None,
    timeout: int = 300,
) -> Callable:
    """
    RPC 风格任务装饰器。
    用于需要同步等待结果的场景(如紧急预警)。

    使用方式:
        @rpc_task_handler(name="emergency_alert")
        def emergency_alert(alert_data: dict) -> dict:
            ...
    """
    def decorator(func: Callable) -> Any:
        @celery_app.task(
            name=name or f"{func.__module__}.{func.__name__}",
            bind=True,
        )
        @functools.wraps(func)
        def wrapper(self, *args, **kwargs):
            task_name = name or func.__name__
            logger.info(f"RPC task started: {task_name}")
            try:
                result = func(*args, **kwargs)
                logger.info(f"RPC task completed: {task_name}")
                return result
            except Exception as exc:
                logger.error(f"RPC task failed: {task_name}, error: {exc}")
                raise

        wrapper._rpc_timeout = timeout
        return wrapper
    return decorator
