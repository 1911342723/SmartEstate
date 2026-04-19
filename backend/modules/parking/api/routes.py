"""
停车模块 API 路由。
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from shared.auth import get_current_user
from shared.permissions import require_management, require_staff
from modules.parking.schemas import (
    ParkingSpaceCreate, ParkingSpaceUpdate, ParkingSpaceResponse, ParkingSpaceListResponse,
    ParkingRecordCreate, ParkingRecordResponse, ParkingRecordListResponse,
    MoveCarRequestCreate, MoveCarRequestResponse,
)
from modules.parking.use_cases.manage_parking import (
    create_parking_space, list_parking_spaces, update_parking_space,
    create_parking_record, list_parking_records,
    create_move_car_request,
)

router = APIRouter()


@router.post("/spaces", response_model=ParkingSpaceResponse, status_code=201)
async def api_create_space(
    data: ParkingSpaceCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await create_parking_space(db, data)


@router.get("/spaces", response_model=ParkingSpaceListResponse)
async def api_list_spaces(
    space_type: str | None = None,
    status: str | None = None,
    community_id: str | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await list_parking_spaces(
        db, space_type=space_type, status_filter=status,
        community_id=community_id, page=page, size=size,
    )


@router.patch("/spaces/{space_id}", response_model=ParkingSpaceResponse)
async def api_update_space(
    space_id: str,
    data: ParkingSpaceUpdate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await update_parking_space(db, space_id, data)


@router.post("/records", response_model=ParkingRecordResponse, status_code=201)
async def api_create_record(
    data: ParkingRecordCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await create_parking_record(db, data)


@router.get("/records", response_model=ParkingRecordListResponse)
async def api_list_records(
    plate_number: str | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await list_parking_records(db, plate_number=plate_number, page=page, size=size)


@router.post("/move-car", response_model=MoveCarRequestResponse, status_code=201)
async def api_move_car_request(
    data: MoveCarRequestCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return await create_move_car_request(db, data, requester_id=user["user_id"])
