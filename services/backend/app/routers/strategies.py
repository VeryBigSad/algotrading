from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import asyncio
import logging

from app.database import get_db
from app.middleware.jwt_auth import get_current_user
from app.models.users import User
from app.models.strategies import Strategy
from app.schemas.trading import StrategyResponse, StrategyCreate, StrategyUpdate
from app.trading.engine import get_trading_engine

router = APIRouter(prefix="/api/v1/strategies", tags=["strategies"])
logger = logging.getLogger(__name__)


@router.get("", response_model=List[StrategyResponse])
async def list_strategies(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logger.info(f"User {current_user.id} requested strategies list")

    try:
        strategies = db.query(Strategy).all()

        result = []
        for strategy in strategies:
            result.append(StrategyResponse(
                id=strategy.id,
                name=strategy.name,
                class_name=strategy.class_name,
                parameters=strategy.parameters,
                is_active=strategy.is_active,
                trading_mode=strategy.trading_mode,
                description=strategy.description,
                created_at=strategy.created_at,
                updated_at=strategy.updated_at
            ))

        return result

    except Exception as e:
        logger.error(f"Failed to list strategies: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Database error")


@router.post("", response_model=StrategyResponse)
async def create_strategy(
    strategy: StrategyCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logger.info(f"User {current_user.id} creating strategy: {strategy.name}")

    existing = db.query(Strategy).filter(Strategy.name == strategy.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Strategy name already exists")

    try:
        new_strategy = Strategy(
            name=strategy.name,
            class_name=strategy.class_name,
            parameters=strategy.parameters,
            trading_mode=strategy.trading_mode,
            description=strategy.description,
            is_active=False
        )

        db.add(new_strategy)
        db.commit()
        db.refresh(new_strategy)

        logger.info(f"Strategy created: {new_strategy.id}")

        return StrategyResponse(
            id=new_strategy.id,
            name=new_strategy.name,
            class_name=new_strategy.class_name,
            parameters=new_strategy.parameters,
            is_active=new_strategy.is_active,
            trading_mode=new_strategy.trading_mode,
            description=new_strategy.description,
            created_at=new_strategy.created_at,
            updated_at=new_strategy.updated_at
        )

    except Exception as e:
        db.rollback()
        logger.error(f"Failed to create strategy: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Database error")


@router.patch("/{strategy_id}", response_model=StrategyResponse)
async def update_strategy(
    strategy_id: int,
    updates: StrategyUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logger.info(f"User {current_user.id} updating strategy {strategy_id}")

    strategy = db.query(Strategy).filter(Strategy.id == strategy_id).first()
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")

    try:
        if updates.parameters is not None:
            strategy.parameters = updates.parameters
        if updates.description is not None:
            strategy.description = updates.description
        if updates.trading_mode is not None:
            strategy.trading_mode = updates.trading_mode

        db.commit()
        db.refresh(strategy)

        logger.info(f"Strategy {strategy_id} updated")

        return StrategyResponse(
            id=strategy.id,
            name=strategy.name,
            class_name=strategy.class_name,
            parameters=strategy.parameters,
            is_active=strategy.is_active,
            trading_mode=strategy.trading_mode,
            description=strategy.description,
            created_at=strategy.created_at,
            updated_at=strategy.updated_at
        )

    except Exception as e:
        db.rollback()
        logger.error(f"Failed to update strategy: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Database error")


@router.post("/{strategy_id}/start")
async def start_strategy(
    strategy_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logger.info(f"User {current_user.id} starting strategy {strategy_id}")

    strategy = db.query(Strategy).filter(Strategy.id == strategy_id).first()
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")

    if strategy.is_active:
        raise HTTPException(status_code=400, detail="Strategy already active")

    try:
        strategy.is_active = True
        db.commit()

        engine = get_trading_engine()
        await asyncio.to_thread(engine.restart)

        logger.info(f"Strategy {strategy_id} started, engine restarted")

        return {"message": "Strategy started, engine restarted"}

    except Exception as e:
        db.rollback()
        logger.error(f"Failed to start strategy: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to start strategy")


@router.post("/{strategy_id}/stop")
async def stop_strategy(
    strategy_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logger.info(f"User {current_user.id} stopping strategy {strategy_id}")

    strategy = db.query(Strategy).filter(Strategy.id == strategy_id).first()
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")

    if not strategy.is_active:
        raise HTTPException(status_code=400, detail="Strategy not active")

    try:
        strategy.is_active = False
        db.commit()

        engine = get_trading_engine()
        await asyncio.to_thread(engine.restart)

        logger.info(f"Strategy {strategy_id} stopped, engine restarted")

        return {"message": "Strategy stopped, engine restarted"}

    except Exception as e:
        db.rollback()
        logger.error(f"Failed to stop strategy: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to stop strategy")


@router.delete("/{strategy_id}")
async def delete_strategy(
    strategy_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logger.info(f"User {current_user.id} deleting strategy {strategy_id}")

    strategy = db.query(Strategy).filter(Strategy.id == strategy_id).first()
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")

    if strategy.is_active:
        raise HTTPException(status_code=400, detail="Cannot delete active strategy")

    try:
        db.delete(strategy)
        db.commit()

        logger.info(f"Strategy {strategy_id} deleted")

        return {"message": "Strategy deleted"}

    except Exception as e:
        db.rollback()
        logger.error(f"Failed to delete strategy: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Database error")
