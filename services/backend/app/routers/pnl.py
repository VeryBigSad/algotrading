from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, time
import logging

from app.database import get_db
from app.middleware.jwt_auth import get_current_user
from app.models.users import User
from app.models.orders import Order
from app.schemas.trading import PnLResponse
from app.trading.engine import get_trading_engine

router = APIRouter(prefix="/api/v1/pnl", tags=["pnl"])
logger = logging.getLogger(__name__)


@router.get("", response_model=PnLResponse)
async def get_pnl(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logger.info(f"User {current_user.id} requested P&L")

    engine = get_trading_engine()

    if not engine.is_running():
        raise HTTPException(status_code=503, detail="Trading engine not running")

    try:
        pnl_data = engine.get_pnl()

        today_start = datetime.combine(datetime.now().date(), time.min)
        daily_realized = db.query(func.sum(
            (Order.filled_quantity * Order.price) *
            func.cast(Order.side == 'sell', db.bind.dialect.NUMERIC) -
            (Order.filled_quantity * Order.price) *
            func.cast(Order.side == 'buy', db.bind.dialect.NUMERIC)
        )).filter(
            Order.status == 'filled',
            Order.filled_at >= today_start
        ).scalar() or 0.0

        return PnLResponse(
            total_value=pnl_data.get('portfolio_value', 0.0),
            realized_pnl=pnl_data.get('total_pnl', 0.0),
            unrealized_pnl=pnl_data.get('unrealized_pnl', 0.0),
            daily_pnl=float(daily_realized)
        )

    except Exception as e:
        logger.error(f"Failed to get P&L: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Engine error")
