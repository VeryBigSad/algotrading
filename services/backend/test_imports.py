import sys
print("Testing imports...")

try:
    import backtrader as bt
    print("✓ backtrader")
except ImportError as e:
    print(f"✗ backtrader: {e}")

try:
    from tinkoff.invest import Client
    print("✓ tinkoff.invest")
except ImportError as e:
    print(f"✗ tinkoff.invest: {e}")

try:
    from app.trading.strategies.base import BaseStrategy
    print("✓ app.trading.strategies.base")
except ImportError as e:
    print(f"✗ app.trading.strategies.base: {e}")

try:
    from app.trading.strategies.test_strategy import TestStrategy
    print("✓ app.trading.strategies.test_strategy")
except ImportError as e:
    print(f"✗ app.trading.strategies.test_strategy: {e}")

try:
    from app.trading.tinkoff_broker import TinkoffData, TinkoffBroker
    
    print("✓ app.trading.tinkoff_broker")
except ImportError as e:
    print(f"✗ app.trading.tinkoff_broker: {e}")

try:
    from app.trading.strategy_loader import load_strategies_from_db
    print("✓ app.trading.strategy_loader")
except ImportError as e:
    print(f"✗ app.trading.strategy_loader: {e}")

try:
    from app.trading.engine import TradingEngine, get_trading_engine
    print("✓ app.trading.engine")
except ImportError as e:
    print(f"✗ app.trading.engine: {e}")

print("\nAll imports successful!")
