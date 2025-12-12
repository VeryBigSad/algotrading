import backtrader as bt
import logging
from datetime import datetime, timedelta
from typing import Optional
from t_tech.invest import Client, CandleInterval, HistoricCandle
from t_tech.invest.utils import now

logger = logging.getLogger(__name__)


class TinkoffData(bt.DataBase):
    params = (
        ('token', ''),
        ('figi', ''),
        ('ticker', ''),
        ('interval', CandleInterval.CANDLE_INTERVAL_1_MIN),
        ('fromdate', None),
        ('todate', None),
        ('historical', True),
    )

    def __init__(self):
        super().__init__()
        self.client = None
        self.candles = []
        self.idx = 0

    def start(self):
        super().start()

        if not self.params.token:
            logger.error("Tinkoff API token not provided")
            return

        try:
            self.client = Client(self.params.token)

            if self.params.historical:
                self._load_historical_data()

            logger.info(f"Tinkoff data feed started for {self.params.ticker} (FIGI: {self.params.figi})")
        except Exception as e:
            logger.error(f"Failed to initialize Tinkoff client: {e}")
            raise

    def _load_historical_data(self):
        try:
            from_date = self.params.fromdate or (now() - timedelta(days=30))
            to_date = self.params.todate or now()

            with self.client as client:
                candles = []
                for candle in client.market_data.get_candles(
                    figi=self.params.figi,
                    from_=from_date,
                    to=to_date,
                    interval=self.params.interval
                ):
                    candles.append(candle)

                self.candles = sorted(candles, key=lambda x: x.time)
                logger.info(f"Loaded {len(self.candles)} historical candles for {self.params.ticker}")
        except Exception as e:
            logger.error(f"Failed to load historical data: {e}")
            self.candles = []

    def _load(self):
        if self.idx >= len(self.candles):
            return False

        candle = self.candles[self.idx]
        self.idx += 1

        self.lines.datetime[0] = bt.date2num(candle.time)
        self.lines.open[0] = self._quotation_to_float(candle.open)
        self.lines.high[0] = self._quotation_to_float(candle.high)
        self.lines.low[0] = self._quotation_to_float(candle.low)
        self.lines.close[0] = self._quotation_to_float(candle.close)
        self.lines.volume[0] = float(candle.volume)
        self.lines.openinterest[0] = 0

        return True

    def _quotation_to_float(self, quotation) -> float:
        if quotation is None:
            return 0.0
        return float(quotation.units) + float(quotation.nano) / 1e9

    def stop(self):
        super().stop()
        if self.client:
            self.client = None
        logger.info(f"Tinkoff data feed stopped for {self.params.ticker}")


class TinkoffBroker:
    def __init__(self, token: str):
        self.token = token
        self.client = None
        logger.info("TinkoffBroker initialized (paper mode)")

    def connect(self):
        try:
            self.client = Client(self.token)
            logger.info("Connected to Tinkoff API")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Tinkoff API: {e}")
            return False

    def disconnect(self):
        if self.client:
            self.client = None
            logger.info("Disconnected from Tinkoff API")

    def get_instruments(self):
        try:
            with Client(self.token) as client:
                instruments = []
                for share in client.instruments.shares().instruments:
                    instruments.append({
                        'figi': share.figi,
                        'ticker': share.ticker,
                        'name': share.name,
                        'currency': share.currency
                    })
                return instruments
        except Exception as e:
            logger.error(f"Failed to get instruments: {e}")
            return []
