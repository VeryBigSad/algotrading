import pytest
import os
import sys
from unittest.mock import MagicMock, patch, Mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

os.environ['DB_HOST'] = 'localhost'
os.environ['DB_PORT'] = '5432'
os.environ['DB_NAME'] = 'test_db'
os.environ['DB_USER'] = 'test'
os.environ['DB_PASSWORD'] = 'test'
os.environ['JWT_SECRET'] = 'test-secret'
os.environ['TELEGRAM_BOT_TOKEN'] = 'test-token'
os.environ['TINKOFF_API_TOKEN'] = 'test-tinkoff-token'

tinkoff_mock = MagicMock()
tinkoff_invest_mock = MagicMock()
tinkoff_utils_mock = MagicMock()

sys.modules['tinkoff'] = tinkoff_mock
sys.modules['tinkoff.invest'] = tinkoff_invest_mock
sys.modules['tinkoff.invest.utils'] = tinkoff_utils_mock

mock_pg_engine = MagicMock()
mock_ts_engine = MagicMock()

with patch('sqlalchemy.create_engine', side_effect=[mock_pg_engine, mock_ts_engine]):
    from app.config import settings
    from app.database import Base, get_db
    from app.routers.auth import create_jwt
    from app.models.users import User
    from app.models.strategies import Strategy
    from app.trading.engine import TradingEngine, get_trading_engine

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime

with patch('app.trading.engine.TradingEngine.start'):
    with patch('app.database.engine', mock_pg_engine):
        with patch('app.database.timeseries_engine', mock_ts_engine):
            from app.main import app


@pytest.fixture(scope="function")
def test_engine():
    from sqlalchemy import JSON
    from sqlalchemy.dialects import postgresql

    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=None
    )

    for table in Base.metadata.tables.values():
        for column in table.columns:
            if isinstance(column.type, postgresql.JSONB):
                column.type = JSON()

    Base.metadata.create_all(bind=engine)

    yield engine

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def test_db(test_engine):
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        db.close()


@pytest.fixture(scope="function")
def client(test_engine, test_db):
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
            db.commit()
        except:
            db.rollback()
            raise
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def test_user(test_engine):
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    db = TestingSessionLocal()
    user = User(telegram_id=123456, last_login=datetime.utcnow())
    db.add(user)
    db.commit()
    db.refresh(user)
    user_id = user.id
    db.close()
    return user_id


@pytest.fixture
def auth_headers(test_user):
    token = create_jwt(test_user)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_strategy(test_engine):
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    db = TestingSessionLocal()
    strategy = Strategy(
        name="TestStrategy",
        class_name="TestStrategy",
        parameters={"param1": "value1"},
        trading_mode="paper",
        description="Test strategy",
        is_active=False
    )
    db.add(strategy)
    db.commit()
    db.refresh(strategy)
    strategy_id = strategy.id
    strategy_name = strategy.name
    db.close()

    class StrategyProxy:
        def __init__(self, sid, sname):
            self.id = sid
            self.name = sname

    return StrategyProxy(strategy_id, strategy_name)


@pytest.fixture
def mock_engine(monkeypatch):
    mock = MagicMock(spec=TradingEngine)
    mock.is_running.return_value = True
    mock.get_positions.return_value = []
    mock.get_portfolio_value.return_value = 100000.0
    mock.get_cash.return_value = 100000.0
    mock.get_pnl.return_value = {
        'portfolio_value': 100000.0,
        'cash': 100000.0,
        'unrealized_pnl': 0.0,
        'total_pnl': 0.0
    }
    mock.get_status.return_value = {
        'running': True,
        'portfolio_value': 100000.0,
        'cash': 100000.0,
        'positions_count': 0,
        'thread_alive': True
    }

    def mock_get_trading_engine():
        return mock

    monkeypatch.setattr('app.trading.engine.get_trading_engine', mock_get_trading_engine)
    monkeypatch.setattr('app.routers.positions.get_trading_engine', mock_get_trading_engine)
    monkeypatch.setattr('app.routers.pnl.get_trading_engine', mock_get_trading_engine)
    monkeypatch.setattr('app.routers.strategies.get_trading_engine', mock_get_trading_engine)
    monkeypatch.setattr('app.routers.engine.get_trading_engine', mock_get_trading_engine)

    return mock


@pytest.fixture
def mock_tinkoff_broker(monkeypatch):
    mock = MagicMock()
    mock.connect.return_value = True
    mock.disconnect.return_value = True

    monkeypatch.setattr('app.trading.tinkoff_broker.TinkoffBroker', lambda x: mock)

    return mock


@pytest.fixture
def mock_strategy_loader(monkeypatch):
    def mock_load(db):
        return []

    monkeypatch.setattr('app.trading.engine.load_strategies_from_db', mock_load)

    return mock_load
