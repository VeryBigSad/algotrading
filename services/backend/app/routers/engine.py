from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any
from app.trading.engine import get_trading_engine

router = APIRouter(prefix="/api/engine", tags=["engine"])


@router.get("/status")
async def get_engine_status() -> Dict[str, Any]:
    engine = get_trading_engine()
    return engine.get_status()


@router.get("/portfolio")
async def get_portfolio() -> Dict[str, Any]:
    engine = get_trading_engine()
    return {
        'value': engine.get_portfolio_value(),
        'cash': engine.get_cash(),
        'positions': engine.get_positions()
    }


@router.get("/pnl")
async def get_pnl() -> Dict[str, Any]:
    engine = get_trading_engine()
    return engine.get_pnl()


@router.post("/restart")
async def restart_engine() -> Dict[str, str]:
    engine = get_trading_engine()
    try:
        engine.restart()
        return {'status': 'success', 'message': 'Engine restarted successfully'}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to restart engine: {str(e)}")


@router.post("/stop")
async def stop_engine() -> Dict[str, str]:
    engine = get_trading_engine()
    try:
        engine.stop()
        return {'status': 'success', 'message': 'Engine stopped successfully'}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to stop engine: {str(e)}")


@router.post("/start")
async def start_engine() -> Dict[str, str]:
    engine = get_trading_engine()
    try:
        engine.start()
        return {'status': 'success', 'message': 'Engine started successfully'}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start engine: {str(e)}")
