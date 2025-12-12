from pydantic import BaseModel
from datetime import datetime


class PositionResponse(BaseModel):
    ticker: str
    quantity: float
    entry_price: float
    current_price: float | None
    unrealized_pnl: float | None
    opened_at: datetime | None


class OrderResponse(BaseModel):
    id: int
    ticker: str
    order_type: str
    side: str
    quantity: float
    price: float | None
    filled_quantity: float
    status: str
    created_at: datetime
    filled_at: datetime | None


class PnLResponse(BaseModel):
    total_value: float
    realized_pnl: float
    unrealized_pnl: float
    daily_pnl: float


class StrategyResponse(BaseModel):
    id: int
    name: str
    class_name: str
    parameters: dict
    is_active: bool
    trading_mode: str
    description: str | None
    created_at: datetime
    updated_at: datetime | None


class StrategyCreate(BaseModel):
    name: str
    class_name: str
    parameters: dict = {}
    trading_mode: str = "paper"
    description: str | None = None


class StrategyUpdate(BaseModel):
    parameters: dict | None = None
    description: str | None = None
    trading_mode: str | None = None
