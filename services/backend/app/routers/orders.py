from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import logging

from app.database import get_db
from app.middleware.jwt_auth import get_current_user
from app.models.users import User
from app.models.orders import Order
from app.schemas.trading import OrderResponse
from app.trading.engine import get_trading_engine

router = APIRouter(prefix="/api/v1/orders", tags=["orders"])
logger = logging.getLogger(__name__)


@router.get("", response_model=List[OrderResponse])
async def get_orders(
    strategy_id: int | None = None,
    status: str | None = None,
    limit: int = 100,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logger.info(f"User {current_user.id} requested orders (strategy_id={strategy_id}, status={status})")

    try:
        query = db.query(Order)

        if strategy_id:
            query = query.filter(Order.strategy_id == strategy_id)
        if status:
            query = query.filter(Order.status == status)

        db_orders = query.order_by(Order.created_at.desc()).offset(offset).limit(limit).all()

        result = []
        for order in db_orders:
            result.append(OrderResponse(
                id=order.id,
                ticker=order.ticker,
                order_type=order.order_type,
                side=order.side,
                quantity=order.quantity,
                price=order.price,
                filled_quantity=order.filled_quantity,
                status=order.status,
                created_at=order.created_at,
                filled_at=order.filled_at
            ))

        return result

    except Exception as e:
        logger.error(f"Failed to get orders: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Database error")
