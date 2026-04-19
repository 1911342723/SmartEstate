"""
财务数据分析 Agent(极致透明化流式输出)。
通过 SSE 将每一步 SQL 查询和分析逻辑实时推送到前端。
"""

import json
import logging
from collections.abc import AsyncGenerator
from decimal import Decimal

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.ai_client import create_chat_completion
from infrastructure.event_bus import EventBus, EventType, SSEEvent
from modules.financial.domain.models import FinancialLedger, MeterReading
from modules.financial.schemas import FinancialReportRequest

logger = logging.getLogger(__name__)


class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)


async def analyze_financial_stream(
    db: AsyncSession,
    request: FinancialReportRequest,
    event_bus: EventBus,
) -> AsyncGenerator[str, None]:
    """
    财务数据分析 Agent 流式执行。
    禁止黑盒: 每一步操作翻译为人类可读说明。
    """
    try:
        # Step 1: 查询收入汇总
        yield SSEEvent(EventType.AGENT_STEP, "正在查询收入流水汇总...").to_sse()
        yield SSEEvent(EventType.AGENT_TOOL_CALL, "query_financial_records(type='income')").to_sse()

        income_stmt = select(
            FinancialLedger.category,
            func.sum(FinancialLedger.amount).label("total"),
        ).where(FinancialLedger.debit_account.like("cash%"))

        if request.building:
            income_stmt = income_stmt.where(FinancialLedger.building == request.building)
            yield SSEEvent(EventType.AGENT_STEP, f"筛选楼栋: {request.building}").to_sse()

        income_stmt = income_stmt.group_by(FinancialLedger.category)
        result = await db.execute(income_stmt)
        income_data = [{"category": r[0], "total": float(r[1])} for r in result.all()]

        # Step 2: 查询支出汇总
        yield SSEEvent(EventType.AGENT_STEP, "正在查询支出流水汇总...").to_sse()
        yield SSEEvent(EventType.AGENT_TOOL_CALL, "query_financial_records(type='expense')").to_sse()

        expense_stmt = select(
            FinancialLedger.category,
            func.sum(FinancialLedger.amount).label("total"),
        ).where(FinancialLedger.credit_account.like("cash%"))

        if request.building:
            expense_stmt = expense_stmt.where(FinancialLedger.building == request.building)

        expense_stmt = expense_stmt.group_by(FinancialLedger.category)
        result = await db.execute(expense_stmt)
        expense_data = [{"category": r[0], "total": float(r[1])} for r in result.all()]

        # Step 3: 查询水电表读数
        yield SSEEvent(EventType.AGENT_STEP, "正在核对公用电表读数...").to_sse()

        meter_stmt = select(MeterReading)
        if request.building:
            meter_stmt = meter_stmt.where(MeterReading.building == request.building)
        meter_stmt = meter_stmt.order_by(MeterReading.reading_date.desc()).limit(10)
        result = await db.execute(meter_stmt)
        meter_data = result.scalars().all()

        # Step 4: 生成 ECharts 图表
        yield SSEEvent(EventType.AGENT_STEP, "正在生成收支分析图表...").to_sse()

        chart_config = {
            "title": {"text": "物业收支分析"},
            "tooltip": {"trigger": "axis"},
            "legend": {"data": ["收入", "支出"]},
            "xAxis": {
                "type": "category",
                "data": list(set(
                    [d["category"] for d in income_data] +
                    [d["category"] for d in expense_data]
                )),
            },
            "yAxis": {"type": "value", "name": "金额(元)"},
            "series": [
                {
                    "name": "收入",
                    "type": "bar",
                    "data": [d["total"] for d in income_data],
                },
                {
                    "name": "支出",
                    "type": "bar",
                    "data": [d["total"] for d in expense_data],
                },
            ],
        }

        yield SSEEvent(EventType.CHART_CONFIG, chart_config).to_sse()

        # Step 5: AI 生成文字分析报告
        yield SSEEvent(EventType.AGENT_STEP, "正在生成文字分析报告...").to_sse()

        analysis_context = json.dumps({
            "income": income_data,
            "expense": expense_data,
            "building": request.building,
        }, cls=DecimalEncoder, ensure_ascii=False)

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a professional financial analyst for a property management company. "
                    "Based on the provided financial data, generate a comprehensive monthly report. "
                    "Include: income/expense summary, year-over-year comparison insights, "
                    "cost optimization suggestions. Respond in Chinese."
                ),
            },
            {"role": "user", "content": f"Financial Data:\n{analysis_context}"},
        ]

        response = await create_chat_completion(messages=messages, stream=True)
        async for chunk in response:
            if chunk.choices and chunk.choices[0].delta.content:
                yield SSEEvent(EventType.TEXT_DELTA, chunk.choices[0].delta.content).to_sse()

        yield SSEEvent(EventType.DONE, "completed").to_sse()

    except Exception as e:
        logger.error(f"Financial analysis failed: {e}")
        yield SSEEvent(EventType.ERROR, str(e)).to_sse()
