from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import settings
from app.database import Base, TimeseriesBase, engine, timeseries_engine
from app.routers import auth, me, positions, orders, pnl, strategies
from app.routers import engine as engine_router
from app.trading.engine import get_trading_engine
import logging

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting application...")
    Base.metadata.create_all(bind=engine)
    TimeseriesBase.metadata.create_all(bind=timeseries_engine)
    logger.info("Database tables created")

    trading_engine = get_trading_engine()
    app.state.trading_engine = trading_engine
    trading_engine.start()
    logger.info("Trading engine started")

    yield

    logger.info("Shutting down application...")
    trading_engine.stop()
    logger.info("Trading engine stopped")


app = FastAPI(
    title="Algotrading Platform API",
    description="REST API for midfreq trading platform",
    version="0.1.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(me.router)
app.include_router(engine_router.router)
app.include_router(positions.router)
app.include_router(orders.router)
app.include_router(pnl.router)
app.include_router(strategies.router)


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/")
async def root():
    return {"message": "Algotrading Platform API"}
