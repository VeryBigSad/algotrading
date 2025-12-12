import backtrader as bt
import threading
import logging
from typing import Optional, Dict, List, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.config import settings
from app.database import SessionLocal
from app.trading.strategy_loader import load_strategies_from_db
from app.trading.tinkoff_broker import TinkoffData, TinkoffBroker
from app.models.orders import Order
from app.models.positions import Position

logger = logging.getLogger(__name__)


class TradingEngine:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if hasattr(self, '_initialized'):
            return

        self.cerebro: Optional[bt.Cerebro] = None
        self.broker: Optional[TinkoffBroker] = None
        self.thread: Optional[threading.Thread] = None
        self.running = False
        self.state_lock = threading.Lock()
        self.strategies_data = {}
        self._initialized = True

        logger.info("TradingEngine initialized")

    def start(self):
        with self.state_lock:
            if self.running:
                logger.warning("Engine already running")
                return

            try:
                self.cerebro = bt.Cerebro()
                self.cerebro.broker.setcash(100000.0)
                self.cerebro.broker.setcommission(commission=0.001)

                self.broker = TinkoffBroker(settings.TINKOFF_API_TOKEN)
                self.broker.connect()

                db = SessionLocal()
                try:
                    strategies = load_strategies_from_db(db)

                    if not strategies:
                        logger.warning("No strategies to load, engine will start idle")
                    else:
                        for strategy_class, params, strategy_id in strategies:
                            self.cerebro.addstrategy(strategy_class, **params)
                            logger.info(f"Added strategy: {params.get('strategy_name')} (ID: {strategy_id})")

                    data = TinkoffData(
                        token=settings.TINKOFF_API_TOKEN,
                        figi='BBG004730N88',
                        ticker='SBER',
                        fromdate=datetime.now() - timedelta(days=30),
                        todate=datetime.now(),
                        historical=True
                    )
                    self.cerebro.adddata(data)
                    logger.info("Added Tinkoff data feed for SBER")

                finally:
                    db.close()

                self.running = True
                self.thread = threading.Thread(target=self._run_cerebro, daemon=True)
                self.thread.start()

                logger.info("TradingEngine started successfully")

            except Exception as e:
                logger.error(f"Failed to start TradingEngine: {e}", exc_info=True)
                self.running = False
                raise

    def _run_cerebro(self):
        try:
            logger.info("Cerebro thread started, running backtest/live trading...")
            start_value = self.cerebro.broker.getvalue()
            logger.info(f"Starting portfolio value: {start_value:.2f}")

            self.cerebro.run()

            end_value = self.cerebro.broker.getvalue()
            logger.info(f"Ending portfolio value: {end_value:.2f}")
            logger.info(f"Total PnL: {end_value - start_value:.2f}")

        except Exception as e:
            logger.error(f"Error in Cerebro thread: {e}", exc_info=True)
        finally:
            with self.state_lock:
                self.running = False
            logger.info("Cerebro thread finished")

    def stop(self):
        with self.state_lock:
            if not self.running:
                logger.warning("Engine not running")
                return

            logger.info("Stopping TradingEngine...")
            self.running = False

            if self.broker:
                self.broker.disconnect()

            if self.thread and self.thread.is_alive():
                self.thread.join(timeout=10)

            self.cerebro = None
            self.thread = None

            logger.info("TradingEngine stopped")

    def restart(self):
        logger.info("Restarting TradingEngine...")
        self.stop()
        threading.Event().wait(2)
        self.start()

    def get_portfolio_value(self) -> float:
        with self.state_lock:
            if self.cerebro and self.running:
                return self.cerebro.broker.getvalue()
            return 0.0

    def get_cash(self) -> float:
        with self.state_lock:
            if self.cerebro and self.running:
                return self.cerebro.broker.getcash()
            return 0.0

    def get_positions(self) -> List[Dict[str, Any]]:
        with self.state_lock:
            if not self.cerebro or not self.running:
                return []

            positions = []
            try:
                for data in self.cerebro.datas:
                    position = self.cerebro.broker.getposition(data)
                    if position.size != 0:
                        positions.append({
                            'ticker': getattr(data, '_name', 'UNKNOWN'),
                            'size': position.size,
                            'price': position.price,
                            'value': position.size * data.close[0]
                        })
            except Exception as e:
                logger.error(f"Error getting positions: {e}")

            return positions

    def get_pnl(self) -> Dict[str, float]:
        with self.state_lock:
            if not self.cerebro or not self.running:
                return {'total_pnl': 0.0, 'unrealized_pnl': 0.0}

            try:
                current_value = self.cerebro.broker.getvalue()
                cash = self.cerebro.broker.getcash()
                unrealized = current_value - cash

                return {
                    'portfolio_value': current_value,
                    'cash': cash,
                    'unrealized_pnl': unrealized,
                    'total_pnl': current_value - 100000.0
                }
            except Exception as e:
                logger.error(f"Error calculating PnL: {e}")
                return {'total_pnl': 0.0, 'unrealized_pnl': 0.0}

    def is_running(self) -> bool:
        with self.state_lock:
            return self.running

    def get_status(self) -> Dict[str, Any]:
        with self.state_lock:
            return {
                'running': self.running,
                'portfolio_value': self.get_portfolio_value(),
                'cash': self.get_cash(),
                'positions_count': len(self.get_positions()),
                'thread_alive': self.thread.is_alive() if self.thread else False
            }


_engine_instance: Optional[TradingEngine] = None


def get_trading_engine() -> TradingEngine:
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = TradingEngine()
    return _engine_instance
