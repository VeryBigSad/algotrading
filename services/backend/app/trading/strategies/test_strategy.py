import backtrader as bt
from app.trading.strategies.base import BaseStrategy


class TestStrategy(BaseStrategy):
    params = (
        ('fast_period', 10),
        ('slow_period', 30),
        ('strategy_id', None),
        ('strategy_name', 'TestStrategy'),
    )

    def __init__(self):
        super().__init__()
        self.fast_sma = bt.indicators.SMA(self.datas[0].close, period=self.params.fast_period)
        self.slow_sma = bt.indicators.SMA(self.datas[0].close, period=self.params.slow_period)
        self.crossover = bt.indicators.CrossOver(self.fast_sma, self.slow_sma)

    def next(self):
        if self.order:
            return

        if not self.position:
            if self.crossover > 0:
                self.log(f'BUY SIGNAL, Fast: {self.fast_sma[0]:.2f}, Slow: {self.slow_sma[0]:.2f}')
                self.order = self.buy()
        else:
            if self.crossover < 0:
                self.log(f'SELL SIGNAL, Fast: {self.fast_sma[0]:.2f}, Slow: {self.slow_sma[0]:.2f}')
                self.order = self.sell()
