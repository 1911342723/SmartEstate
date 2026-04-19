"""
财务模块 Pydantic Schema。
"""

from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class LedgerEntryCreate(BaseModel):
    transaction_date: datetime
    debit_account: str = Field(..., max_length=64)
    credit_account: str = Field(..., max_length=64)
    amount: Decimal = Field(..., gt=0)
    building: str | None = None
    description: str
    category: str
    receipt_urls: list[str] | None = None


class LedgerEntryResponse(BaseModel):
    id: str
    entry_number: str
    sequence: int
    transaction_date: datetime
    debit_account: str
    credit_account: str
    amount: Decimal
    building: str | None
    description: str
    category: str
    hash_value: str
    created_at: datetime

    model_config = {"from_attributes": True}


class LedgerListResponse(BaseModel):
    items: list[LedgerEntryResponse]
    total: int


class FinancialReportRequest(BaseModel):
    """财务分析请求。"""
    building: str | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
    analysis_type: str = Field(default="monthly_summary")


class MeterReadingCreate(BaseModel):
    building: str
    meter_type: str
    reading_value: Decimal
    reading_date: datetime
    unit: str = "kWh"
