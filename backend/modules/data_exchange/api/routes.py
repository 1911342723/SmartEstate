"""
数据导入导出 API 路由。
"""

import io
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from shared.auth import get_current_user
from modules.data_exchange.use_cases.export_data import export_resource
from modules.data_exchange.use_cases.import_data import import_resource

router = APIRouter()

SUPPORTED_RESOURCES = {"owners", "properties", "bills", "tenants"}


@router.post("/import/{resource_type}")
async def api_import_data(
    resource_type: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """
    导入 Excel 数据。
    支持的 resource_type: owners, properties, bills, tenants
    """
    if resource_type not in SUPPORTED_RESOURCES:
        raise HTTPException(status_code=400, detail=f"不支持的资源类型: {resource_type}")

    if not file.filename or not file.filename.endswith((".xlsx", ".xls")):
        raise HTTPException(status_code=400, detail="请上传 Excel 文件(.xlsx/.xls)")

    content = await file.read()
    result = await import_resource(db, resource_type, content, operator_id=user["user_id"])
    return result


@router.get("/export/{resource_type}")
async def api_export_data(
    resource_type: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """
    导出 Excel 数据。
    支持的 resource_type: owners, properties, bills, tenants
    """
    if resource_type not in SUPPORTED_RESOURCES:
        raise HTTPException(status_code=400, detail=f"不支持的资源类型: {resource_type}")

    output = await export_resource(db, resource_type)
    return StreamingResponse(
        io.BytesIO(output),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={resource_type}_export.xlsx"},
    )
