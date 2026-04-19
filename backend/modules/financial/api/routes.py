"""
财务模块 API 路由。
"""

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database import get_db
from infrastructure.event_bus import EventBus
from shared.auth import get_current_user
from modules.financial.schemas import (
    LedgerEntryCreate, LedgerEntryResponse, LedgerListResponse,
    FinancialReportRequest, MeterReadingCreate,
)
from modules.financial.use_cases.manage_ledger import (
    create_ledger_entry, list_ledger_entries,
)
from modules.financial.use_cases.financial_analysis import analyze_financial_stream

router = APIRouter()


@router.post("/ledger", response_model=LedgerEntryResponse, status_code=201)
async def api_create_ledger(
    data: LedgerEntryCreate,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """创建财务流水(复式记账)。"""
    return await create_ledger_entry(db, data, operator_id=user["user_id"])


@router.get("/ledger", response_model=LedgerListResponse)
async def api_list_ledger(
    category: str | None = None,
    building: str | None = None,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """财务流水列表。"""
    return await list_ledger_entries(db, category=category, building=building, page=page, size=size)


@router.post("/analysis/stream")
async def api_financial_analysis(
    request: FinancialReportRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """财务数据分析 Agent(SSE 流式输出)。"""
    event_bus = EventBus()
    return StreamingResponse(
        analyze_financial_stream(db, request, event_bus),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


# ===== 财务报表 =====

@router.get("/reports/{report_type}")
async def api_get_report(
    report_type: str,
    year: int | None = None,
    month: int | None = None,
    community_id: str | None = None,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取财务报表(daily/monthly/annual)。"""
    from modules.financial.use_cases.generate_report import generate_financial_report
    return await generate_financial_report(
        db, report_type=report_type, year=year, month=month, community_id=community_id,
    )


# ===== 业委会透明化报告 =====

@router.post("/committee-report/stream")
async def api_committee_report_stream(
    request: FinancialReportRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """业委会透明化报告(SSE 流式生成)。"""
    from modules.skills.financial_analysis.provider import FinancialAnalysisSkill
    from modules.financial.use_cases.generate_report import generate_financial_report

    report_data = await generate_financial_report(
        db, report_type="monthly", community_id=request.community_id if hasattr(request, "community_id") else None,
    )

    skill = FinancialAnalysisSkill()
    return StreamingResponse(
        skill.analyze_stream(str(report_data), period="monthly"),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )

