from sqlalchemy import Column, Integer, String, Boolean, DateTime, func, Text
from sqlalchemy.dialects.postgresql import JSONB
from app.database import Base


class Strategy(Base):
    __tablename__ = "strategies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    class_name = Column(String, nullable=False)
    parameters = Column(JSONB, default={})
    is_active = Column(Boolean, default=False)
    trading_mode = Column(String, default="paper")
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
