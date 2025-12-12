# Phase 2 Verification Steps

## Prerequisites

1. Start postgres:
```bash
cd /Users/mkhroma/personal/algotrading/services
docker-compose up -d
```

2. Setup venv and install deps:
```bash
cd /Users/mkhroma/personal/algotrading/services/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Test Steps

### 1. Seed Test Strategy

```bash
cd /Users/mkhroma/personal/algotrading/services/backend
source venv/bin/activate
python scripts/seed_test_strategy.py
```

Expected output:
```
Created test strategy (ID: 1)

All strategies in DB:
  - Test SMA (ID: 1, Active: True, Mode: paper)
```

### 2. Start Backend

```bash
cd /Users/mkhroma/personal/algotrading/services/backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

Expected logs:
```
INFO:     Started server process
INFO:     Application startup complete
INFO:     TradingEngine initialized
INFO:     Loaded strategy: Test SMA (TestStrategy)
INFO:     Added Tinkoff data feed for SBER
INFO:     TradingEngine started successfully
INFO:     Cerebro thread started, running backtest/live trading...
INFO:     Starting portfolio value: 100000.00
```

### 3. Test Engine APIs

Check engine status:
```bash
curl http://localhost:8000/api/engine/status
```

Expected response:
```json
{
  "running": true,
  "portfolio_value": 100000.0,
  "cash": 100000.0,
  "positions_count": 0,
  "thread_alive": true
}
```

Get portfolio:
```bash
curl http://localhost:8000/api/engine/portfolio
```

Get PnL:
```bash
curl http://localhost:8000/api/engine/pnl
```

Test restart:
```bash
curl -X POST http://localhost:8000/api/engine/restart
```

### 4. Verify Logs

Check backend logs for:
- [x] Strategy loaded from DB
- [x] Tinkoff data feed initialized
- [x] Cerebro thread started
- [x] Portfolio value displayed
- [x] No errors

### 5. Stop Backend

Ctrl+C backend process

Expected logs:
```
INFO:     Shutting down application...
INFO:     Stopping TradingEngine...
INFO:     Trading engine stopped
```

## Known Issues

1. **Tinkoff API Token**: Using dummy token for testing, real token needed for live data
2. **Data Feed**: Currently loads 30 days historical for SBER (FIGI: BBG004730N88)
3. **Engine Restart**: Takes ~2-5s (acceptable per user decision)
4. **Strategy Module Loading**: Expects strategy files named as lowercase class_name (e.g., TestStrategy -> test_strategy.py)

## Implementation Summary

Created:
- `/app/trading/strategies/base.py` - Base strategy class
- `/app/trading/strategies/test_strategy.py` - Test SMA crossover strategy
- `/app/trading/tinkoff_broker.py` - Tinkoff data feed + broker wrapper
- `/app/trading/strategy_loader.py` - Load strategies from DB
- `/app/trading/engine.py` - Trading engine core (singleton, threaded)
- `/app/routers/engine.py` - Engine API endpoints
- `/scripts/seed_test_strategy.py` - Test data seeding

Modified:
- `/app/main.py` - Added engine lifecycle (start/stop on app startup/shutdown)
- `/app/config.py` - Added defaults for tokens (dev mode)
- `/requirements.txt` - Added protobuf for Tinkoff API

Features:
- Singleton engine pattern
- Thread-safe state access (locks)
- Strategy loading from DB
- Backtrader integration
- Custom Tinkoff data feed
- Paper mode only (Phase 7 for real trading)
- Engine restart API
- Portfolio/PnL/positions queries

Next Steps (Phase 3+):
- Real-time data streaming (currently historical)
- Order persistence to DB (notify_order callback)
- Position persistence to DB (notify_trade callback)
- Multiple instruments support
- Strategy hot-reload improvements
- WebSocket for live updates (instead of polling)
