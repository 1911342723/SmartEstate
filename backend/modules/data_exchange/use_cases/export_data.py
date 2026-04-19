"""
数据导出用例。
使用 openpyxl 生成 Excel 文件。
"""

import logging
from io import BytesIO

from openpyxl import Workbook
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

# 各类资源导出列定义
_EXPORT_COLUMNS = {
    "owners": ["id", "name", "phone", "id_card", "created_at"],
    "properties": ["id", "building", "unit", "room_number", "area", "floor", "property_type", "created_at"],
    "bills": ["id", "bill_number", "property_id", "total_amount", "paid_amount", "status", "due_date", "created_at"],
    "tenants": ["id", "name", "phone", "id_card", "created_at"],
}


async def export_resource(db: AsyncSession, resource_type: str) -> bytes:
    """导出指定资源为 Excel 文件。"""
    model_cls = _get_model_class(resource_type)
    columns = _EXPORT_COLUMNS.get(resource_type, [])

    result = await db.execute(select(model_cls))
    items = result.scalars().all()

    wb = Workbook()
    ws = wb.active
    ws.title = resource_type

    # 写表头
    ws.append(columns)

    # 写数据
    for item in items:
        row = []
        for col in columns:
            val = getattr(item, col, "")
            row.append(str(val) if val is not None else "")
        ws.append(row)

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output.read()


def _get_model_class(resource_type: str):
    """根据资源类型返回模型类。"""
    if resource_type == "owners":
        from modules.property.domain.models import Owner
        return Owner
    elif resource_type == "properties":
        from modules.property.domain.models import Property
        return Property
    elif resource_type == "bills":
        from modules.billing.domain.models import Bill
        return Bill
    elif resource_type == "tenants":
        from modules.tenant.domain.models import Tenant
        return Tenant
    raise ValueError(f"Unknown resource type: {resource_type}")
