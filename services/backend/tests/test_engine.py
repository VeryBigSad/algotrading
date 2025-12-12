import pytest
import threading
import time
from unittest.mock import MagicMock, patch
from app.trading.engine import TradingEngine, get_trading_engine


@pytest.mark.unit
def test_engine_singleton():
    engine1 = TradingEngine()
    engine2 = TradingEngine()
    assert engine1 is engine2


@pytest.mark.unit
def test_get_trading_engine():
    engine1 = get_trading_engine()
    engine2 = get_trading_engine()
    assert engine1 is engine2
    assert isinstance(engine1, TradingEngine)


@pytest.mark.unit
def test_engine_initialization(mock_tinkoff_broker, mock_strategy_loader):
    engine = TradingEngine()
    assert hasattr(engine, 'cerebro')
    assert hasattr(engine, 'running')
    assert hasattr(engine, 'state_lock')
    assert engine.running is False


@pytest.mark.unit
@patch('app.trading.engine.bt.Cerebro')
@patch('app.trading.engine.TinkoffBroker')
@patch('app.trading.engine.TinkoffData')
def test_engine_start(mock_data, mock_broker_cls, mock_cerebro_cls, mock_strategy_loader):
    mock_cerebro = MagicMock()
    mock_cerebro.broker.getvalue.return_value = 100000.0
    mock_cerebro_cls.return_value = mock_cerebro

    mock_broker = MagicMock()
    mock_broker.connect.return_value = True
    mock_broker_cls.return_value = mock_broker

    engine = TradingEngine()

    if hasattr(engine, '_initialized'):
        del engine._initialized
    engine.__init__()

    engine.start()

    time.sleep(0.5)

    assert engine.running is True
    assert engine.cerebro is not None
    mock_broker.connect.assert_called_once()


@pytest.mark.unit
@patch('app.trading.engine.bt.Cerebro')
@patch('app.trading.engine.TinkoffBroker')
@patch('app.trading.engine.TinkoffData')
def test_engine_stop(mock_data, mock_broker_cls, mock_cerebro_cls, mock_strategy_loader):
    mock_cerebro = MagicMock()
    mock_cerebro.broker.getvalue.return_value = 100000.0
    mock_cerebro_cls.return_value = mock_cerebro

    mock_broker = MagicMock()
    mock_broker.connect.return_value = True
    mock_broker_cls.return_value = mock_broker

    engine = TradingEngine()

    if hasattr(engine, '_initialized'):
        del engine._initialized
    engine.__init__()

    engine.start()
    time.sleep(0.5)
    engine.stop()

    assert engine.running is False
    assert engine.cerebro is None
    mock_broker.disconnect.assert_called_once()


@pytest.mark.unit
def test_engine_get_portfolio_value():
    engine = TradingEngine()

    if hasattr(engine, '_initialized'):
        del engine._initialized
    engine.__init__()

    value = engine.get_portfolio_value()
    assert value == 0.0

    mock_cerebro = MagicMock()
    mock_cerebro.broker.getvalue.return_value = 150000.0
    engine.cerebro = mock_cerebro
    engine.running = True

    value = engine.get_portfolio_value()
    assert value == 150000.0


@pytest.mark.unit
def test_engine_get_cash():
    engine = TradingEngine()

    if hasattr(engine, '_initialized'):
        del engine._initialized
    engine.__init__()

    cash = engine.get_cash()
    assert cash == 0.0

    mock_cerebro = MagicMock()
    mock_cerebro.broker.getcash.return_value = 50000.0
    engine.cerebro = mock_cerebro
    engine.running = True

    cash = engine.get_cash()
    assert cash == 50000.0


@pytest.mark.unit
def test_engine_get_positions_empty():
    engine = TradingEngine()

    if hasattr(engine, '_initialized'):
        del engine._initialized
    engine.__init__()

    positions = engine.get_positions()
    assert positions == []


@pytest.mark.unit
def test_engine_get_positions_with_data():
    engine = TradingEngine()

    if hasattr(engine, '_initialized'):
        del engine._initialized
    engine.__init__()

    mock_position = MagicMock()
    mock_position.size = 10
    mock_position.price = 100.0

    mock_data = MagicMock()
    mock_data._name = 'SBER'
    mock_data.close = [105.0]

    mock_cerebro = MagicMock()
    mock_cerebro.broker.getposition.return_value = mock_position
    mock_cerebro.datas = [mock_data]

    engine.cerebro = mock_cerebro
    engine.running = True

    positions = engine.get_positions()
    assert len(positions) == 1
    assert positions[0]['ticker'] == 'SBER'
    assert positions[0]['size'] == 10
    assert positions[0]['price'] == 100.0


@pytest.mark.unit
def test_engine_get_pnl():
    engine = TradingEngine()

    if hasattr(engine, '_initialized'):
        del engine._initialized
    engine.__init__()

    pnl = engine.get_pnl()
    assert pnl['total_pnl'] == 0.0

    mock_cerebro = MagicMock()
    mock_cerebro.broker.getvalue.return_value = 110000.0
    mock_cerebro.broker.getcash.return_value = 90000.0

    engine.cerebro = mock_cerebro
    engine.running = True

    pnl = engine.get_pnl()
    assert pnl['portfolio_value'] == 110000.0
    assert pnl['cash'] == 90000.0
    assert pnl['unrealized_pnl'] == 20000.0
    assert pnl['total_pnl'] == 10000.0


@pytest.mark.unit
def test_engine_is_running():
    engine = TradingEngine()

    if hasattr(engine, '_initialized'):
        del engine._initialized
    engine.__init__()

    assert engine.is_running() is False

    engine.running = True
    assert engine.is_running() is True


@pytest.mark.unit
def test_engine_get_status():
    engine = TradingEngine()

    if hasattr(engine, '_initialized'):
        del engine._initialized
    engine.__init__()

    mock_cerebro = MagicMock()
    mock_cerebro.broker.getvalue.return_value = 100000.0
    mock_cerebro.broker.getcash.return_value = 100000.0
    mock_cerebro.broker.getposition.return_value.size = 0

    engine.cerebro = mock_cerebro
    engine.running = True

    status = engine.get_status()
    assert status['running'] is True
    assert status['portfolio_value'] == 100000.0


@pytest.mark.unit
def test_engine_thread_safety():
    engine = TradingEngine()

    if hasattr(engine, '_initialized'):
        del engine._initialized
    engine.__init__()

    mock_cerebro = MagicMock()
    mock_cerebro.broker.getvalue.return_value = 100000.0
    engine.cerebro = mock_cerebro
    engine.running = True

    results = []

    def access_engine():
        for _ in range(100):
            value = engine.get_portfolio_value()
            results.append(value)

    threads = [threading.Thread(target=access_engine) for _ in range(5)]

    for t in threads:
        t.start()

    for t in threads:
        t.join()

    assert len(results) == 500
    assert all(v == 100000.0 for v in results)
