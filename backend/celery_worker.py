"""
Celery Worker + Beat 启动入口。
命令: celery -A celery_worker.celery_app worker --beat --loglevel=info
"""

from shared.task_handler import celery_app  # noqa: F401

# 自动发现各模块的 tasks.py
celery_app.autodiscover_tasks([
    "modules.billing",
    "modules.tenant",
    "modules.work_order",
    "modules.qa_inspection",
])
