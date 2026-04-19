"""
数据导入用例。
使用 openpyxl 解析 Excel，数据校验后批量入库。
"""

import logging

from openpyxl import load_workbook
from io import BytesIO
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

# 各资源类型的必填列定义
_REQUIRED_COLUMNS = {
    "owners": ["name", "phone"],
    "properties": ["building", "unit", "room_number", "area", "floor"],
    "bills": ["property_id", "total_amount", "due_date"],
    "tenants": ["name", "phone"],
}


async def import_resource(
    db: AsyncSession, resource_type: str, file_content: bytes, operator_id: str
) -> dict:
    """导入 Excel 数据到指定资源表。"""
    wb = load_workbook(BytesIO(file_content), read_only=True)
    ws = wb.active
    if not ws:
        return {"success": False, "error": "Excel 文件为空"}

    rows = list(ws.iter_rows(values_only=True))
    if len(rows) < 2:
        return {"success": False, "error": "Excel 文件至少需要表头和一行数据"}

    headers = [str(h).strip().lower() if h else "" for h in rows[0]]
    required = _REQUIRED_COLUMNS.get(resource_type, [])
    missing = [col for col in required if col not in headers]
    if missing:
        return {"success": False, "error": f"缺少必填列: {', '.join(missing)}"}

    imported = 0
    errors = []

    for idx, row in enumerate(rows[1:], start=2):
        row_data = dict(zip(headers, row))
        try:
            await _import_single_row(db, resource_type, row_data)
            imported += 1
        except Exception as e:
            errors.append({"row": idx, "error": str(e)})

    await db.commit()
    wb.close()

    return {
        "success": True,
        "imported": imported,
        "errors": errors,
        "total_rows": len(rows) - 1,
    }


async def _import_single_row(
    db: AsyncSession, resource_type: str, row_data: dict
) -> None:
    """导入单行数据。"""
    if resource_type == "owners":
        from modules.property.domain.models import Owner
        obj = Owner(
            name=str(row_data["name"]),
            phone=str(row_data["phone"]),
            id_card=str(row_data.get("id_card", "")) or None,
        )
        db.add(obj)

    elif resource_type == "properties":
        from modules.property.domain.models import Property
        obj = Property(
            building=str(row_data["building"]),
            unit=str(row_data["unit"]),
            room_number=str(row_data["room_number"]),
            area=float(row_data["area"]),
            floor=int(row_data["floor"]),
        )
        db.add(obj)

    elif resource_type == "tenants":
        from modules.tenant.domain.models import Tenant
        obj = Tenant(
            name=str(row_data["name"]),
            phone=str(row_data["phone"]),
            id_card=str(row_data.get("id_card", "")) or None,
        )
        db.add(obj)

    elif resource_type == "bills":
        # 账单导入需要更复杂的校验逻辑
        logger.info(f"Bill import row: {row_data}")
