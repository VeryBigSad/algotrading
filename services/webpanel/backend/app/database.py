from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

timeseries_engine = create_engine(settings.timeseries_database_url, pool_pre_ping=True)
TimeseriesSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=timeseries_engine)

Base = declarative_base()
TimeseriesBase = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_timeseries_db():
    db = TimeseriesSessionLocal()
    try:
        yield db
    finally:
        db.close()
