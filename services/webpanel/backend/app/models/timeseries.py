from sqlalchemy import Column, String, Float, DateTime, Index
from app.database import TimeseriesBase


class Candle(TimeseriesBase):
    __tablename__ = "candles"

    ticker = Column(String, primary_key=True)
    timestamp = Column(DateTime(timezone=True), primary_key=True)
    timeframe = Column(String, primary_key=True)
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)

    __table_args__ = (
        Index('idx_ticker_timestamp', 'ticker', 'timestamp'),
        Index('idx_ticker_timeframe_timestamp', 'ticker', 'timeframe', 'timestamp'),
    )
