import backtrader as bt
import logging
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)


class BaseStrategy(bt.Strategy):
    params = (
        ('strategy_id', None),
        ('strategy_name', 'BaseStrategy'),
    )

    def __init__(self):
        self.order = None
        self.position_size = 0
        logger.info(f"Initializing {self.params.strategy_name} (ID: {self.params.strategy_id})")

    def log(self, txt, dt=None):
        dt = dt or self.datas[0].datetime.date(0)
        logger.info(f'[{dt.isoformat()}] {self.params.strategy_name}: {txt}')

    def notify_order(self, order):
        if order.status in [order.Submitted, order.Accepted]:
            return

        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(
                    f'BUY EXECUTED, Price: {order.executed.price:.2f}, '
                    f'Cost: {order.executed.value:.2f}, Comm: {order.executed.comm:.2f}'
                )
            elif order.issell():
                self.log(
                    f'SELL EXECUTED, Price: {order.executed.price:.2f}, '
                    f'Cost: {order.executed.value:.2f}, Comm: {order.executed.comm:.2f}'
                )
            self.order = None

        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log(f'Order Canceled/Margin/Rejected: {order.status}')
            self.order = None

    def notify_trade(self, trade):
        if not trade.isclosed:
            return

        self.log(f'TRADE CLOSED, Gross PnL: {trade.pnl:.2f}, Net PnL: {trade.pnlcomm:.2f}')

    def next(self):
        pass
