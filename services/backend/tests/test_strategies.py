import pytest
from unittest.mock import MagicMock, patch
from app.trading.strategy_loader import load_strategies_from_db, _import_strategy_class
from app.trading.strategies.base import BaseStrategy
from app.trading.strategies.test_strategy import TestStrategy
from app.models.strategies import Strategy


@pytest.mark.unit
def test_load_strategies_from_db_empty(test_db):
    strategies = load_strategies_from_db(test_db)
    assert strategies == []


@pytest.mark.unit
def test_load_strategies_from_db_with_inactive(test_db):
    strategy = Strategy(
        name="TestStrategy",
        class_name="TestStrategy",
        parameters={"fast_period": 10},
        trading_mode="paper",
        is_active=False
    )
    test_db.add(strategy)
    test_db.commit()

    strategies = load_strategies_from_db(test_db)
    assert strategies == []


@pytest.mark.unit
def test_load_strategies_from_db_with_active(test_db):
    strategy = Strategy(
        name="TestStrategy",
        class_name="TestStrategy",
        parameters={"fast_period": 10},
        trading_mode="paper",
        is_active=True
    )
    test_db.add(strategy)
    test_db.commit()

    strategies = load_strategies_from_db(test_db)
    assert len(strategies) == 1
    assert strategies[0][0] == TestStrategy
    assert strategies[0][1]['fast_period'] == 10
    assert strategies[0][1]['strategy_id'] == strategy.id
    assert strategies[0][1]['strategy_name'] == "TestStrategy"
    assert strategies[0][2] == strategy.id


@pytest.mark.unit
def test_load_strategies_from_db_multiple(test_db):
    strategy1 = Strategy(
        name="TestStrategy1",
        class_name="TestStrategy",
        parameters={"fast_period": 10},
        is_active=True
    )
    strategy2 = Strategy(
        name="TestStrategy2",
        class_name="TestStrategy",
        parameters={"fast_period": 20},
        is_active=True
    )
    test_db.add(strategy1)
    test_db.add(strategy2)
    test_db.commit()

    strategies = load_strategies_from_db(test_db)
    assert len(strategies) == 2


@pytest.mark.unit
def test_import_strategy_class_valid():
    strategy_class = _import_strategy_class("TestStrategy")
    assert strategy_class is not None
    assert strategy_class == TestStrategy
    assert issubclass(strategy_class, BaseStrategy)


@pytest.mark.unit
def test_import_strategy_class_invalid():
    strategy_class = _import_strategy_class("NonExistentStrategy")
    assert strategy_class is None


@pytest.mark.unit
def test_base_strategy_initialization():
    mock_data = MagicMock()
    mock_data.datetime.date.return_value = MagicMock()

    with patch('backtrader.Strategy.__init__'):
        strategy = BaseStrategy()
        strategy.datas = [mock_data]
        strategy.params.strategy_id = 1
        strategy.params.strategy_name = "TestBase"

        assert strategy.order is None
        assert strategy.position_size == 0


@pytest.mark.unit
def test_base_strategy_notify_order():
    mock_data = MagicMock()
    mock_data.datetime.date.return_value = MagicMock()

    with patch('backtrader.Strategy.__init__'):
        strategy = BaseStrategy()
        strategy.datas = [mock_data]
        strategy.params.strategy_name = "Test"

        mock_order = MagicMock()
        mock_order.status = mock_order.Submitted

        strategy.notify_order(mock_order)

        mock_order.status = mock_order.Completed
        mock_order.isbuy.return_value = True
        mock_order.executed.price = 100.0
        mock_order.executed.value = 1000.0
        mock_order.executed.comm = 1.0

        strategy.notify_order(mock_order)
        assert strategy.order is None


@pytest.mark.unit
def test_base_strategy_notify_trade():
    mock_data = MagicMock()
    mock_data.datetime.date.return_value = MagicMock()

    with patch('backtrader.Strategy.__init__'):
        strategy = BaseStrategy()
        strategy.datas = [mock_data]
        strategy.params.strategy_name = "Test"

        mock_trade = MagicMock()
        mock_trade.isclosed = False
        strategy.notify_trade(mock_trade)

        mock_trade.isclosed = True
        mock_trade.pnl = 100.0
        mock_trade.pnlcomm = 99.0
        strategy.notify_trade(mock_trade)


@pytest.mark.unit
def test_test_strategy_initialization():
    with patch('backtrader.Strategy.__init__'):
        with patch('backtrader.indicators.SMA'):
            with patch('backtrader.indicators.CrossOver'):
                strategy = TestStrategy()
                strategy.params.fast_period = 10
                strategy.params.slow_period = 30
                strategy.params.strategy_name = "TestStrategy"

                assert hasattr(strategy, 'order')


@pytest.mark.unit
def test_strategy_loader_with_invalid_class(test_db):
    strategy = Strategy(
        name="InvalidStrategy",
        class_name="NonExistentClass",
        parameters={},
        is_active=True
    )
    test_db.add(strategy)
    test_db.commit()

    strategies = load_strategies_from_db(test_db)
    assert len(strategies) == 0


@pytest.mark.unit
def test_load_strategies_from_db_with_empty_params(test_db):
    strategy = Strategy(
        name="TestStrategy",
        class_name="TestStrategy",
        parameters=None,
        is_active=True
    )
    test_db.add(strategy)
    test_db.commit()

    strategies = load_strategies_from_db(test_db)
    assert len(strategies) == 1
    assert strategies[0][1]['strategy_id'] == strategy.id
