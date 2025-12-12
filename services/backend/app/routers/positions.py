from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import logging

from app.database import get_db
from app.middleware.jwt_auth import get_current_user
from app.models.users import User
from app.schemas.trading import PositionResponse
from app.trading.engine import get_trading_engine

router = APIRouter(prefix="/api/v1/positions", tags=["positions"])
logger = logging.getLogger(__name__)


@router.get("", response_model=List[PositionResponse])
async def get_positions(
    strategy_id: int | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logger.info(f"User {current_user.id} requested positions (strategy_id={strategy_id})")

    engine = get_trading_engine()

    if not engine.is_running():
        raise HTTPException(status_code=503, detail="Trading engine not running")

    try:
        positions = engine.get_positions()

        result = []
        for pos in positions:
            result.append(PositionResponse(
                ticker=pos.get('ticker', 'UNKNOWN'),
                quantity=pos.get('size', 0.0),
                entry_price=pos.get('price', 0.0),
                current_price=pos.get('value', 0.0) / pos.get('size', 1.0) if pos.get('size') else None,
                unrealized_pnl=None,
                opened_at=None
            ))

        return result

    except Exception as e:
        logger.error(f"Failed to get positions: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Engine error")
