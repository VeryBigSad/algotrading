# Phase 2 Implementation: Trading Engine Core

## Overview

Implemented Backtrader trading engine with Tinkoff API integration for paper trading.

## Architecture

```
FastAPI App Lifecycle
    ├── Startup: TradingEngine.start()
    │   ├── Initialize Cerebro (100k cash, 0.1% commission)
    │   ├── Load active strategies from DB
    │   ├── Add Tinkoff data feed (SBER historical)
    │   └── Start Cerebro in separate thread
    │
    └── Shutdown: TradingEngine.stop()
        ├── Stop Cerebro thread (10s timeout)
        └── Disconnect from Tinkoff API

Engine Thread (daemon)
    ├── Runs Cerebro.run()
    ├── Executes strategy.next() for each candle
    ├── Logs portfolio value, trades, orders
    └── Thread-safe state access via locks
```

## Files Created

### Trading Core

**`/app/trading/engine.py`** (181 lines)
- `TradingEngine` class (singleton pattern)
- Methods: `start()`, `stop()`, `restart()`, `get_portfolio_value()`, `get_positions()`, `get_pnl()`, `get_status()`
- Thread management: daemon thread + locks
- Cerebro setup: 100k initial capital, 0.1% commission
- Strategy loading from DB on startup

**`/app/trading/tinkoff_broker.py`** (116 lines)
- `TinkoffData` class (extends `bt.DataBase`)
- Historical candle loading from Tinkoff API
- `TinkoffBroker` wrapper for API connection
- FIGI-based instrument queries
- Quotation conversion (units + nano/1e9)

**`/app/trading/strategy_loader.py`** (62 lines)
- `load_strategies_from_db()` - queries active strategies
- Dynamic import of strategy classes
- Parameter injection (strategy_id, strategy_name)
- Error handling per strategy

### Strategies

**`/app/trading/strategies/base.py`** (48 lines)
- `BaseStrategy` extends `bt.Strategy`
- Methods: `log()`, `notify_order()`, `notify_trade()`
- Logs buy/sell execution, PnL, order status
- Base for all user strategies

**`/app/trading/strategies/test_strategy.py`** (25 lines)
- Simple SMA crossover (10/30 periods)
- Buy signal: fast SMA crosses above slow SMA
- Sell signal: fast SMA crosses below slow SMA
- For testing engine functionality

### API

**`/app/routers/engine.py`** (55 lines)
- `GET /api/engine/status` - engine state, thread status
- `GET /api/engine/portfolio` - value, cash, positions
- `GET /api/engine/pnl` - portfolio value, cash, unrealized/total PnL
- `POST /api/engine/restart` - full engine restart (~2-5s)
- `POST /api/engine/start` - start stopped engine
- `POST /api/engine/stop` - stop running engine

### Scripts

**`/scripts/seed_test_strategy.py`** (30 lines)
- Seeds DB with TestStrategy config
- Parameters: fast_period=10, slow_period=30
- Mode: paper, Active: true

**`/test_imports.py`** (45 lines)
- Verifies all trading module imports
- Quick sanity check before running

### Documentation

**`/PHASE2_VERIFICATION.md`** (150 lines)
- Complete verification steps
- Prerequisites, test commands
- Expected outputs
- Known issues

## Files Modified

**`/app/main.py`**
- Added engine import
- Lifespan: `engine.start()` on startup
- Lifespan: `engine.stop()` on shutdown
- Registered `/api/engine` router
- Engine stored in `app.state.trading_engine`

**`/app/config.py`**
- DB_PORT default: 5432 → 5434 (matches docker-compose)
- Added defaults for dev: TINKOFF_API_TOKEN, JWT_SECRET, TELEGRAM_BOT_TOKEN

**`/requirements.txt`**
- Added `protobuf==4.25.1` (required by tinkoff-investments)

## Key Features

### 1. Thread-Safe Architecture
- Engine runs in separate daemon thread
- All state access protected by `threading.Lock`
- Non-blocking FastAPI endpoints

### 2. Strategy Management
- Load active strategies from DB on startup
- Dynamic class import (module: `app.trading.strategies.{class_name.lower()}`)
- JSON params from DB injected into strategy
- Restart required for strategy changes (accepted tradeoff)

### 3. Data Feed
- Custom Backtrader data feed for Tinkoff
- Historical mode: loads 30 days of candles
- Currently: SBER (FIGI: BBG004730N88)
- 1-minute interval candles

### 4. Paper Mode
- Simulated broker in Backtrader
- No real orders to exchange
- Phase 7 will add real trading mode

### 5. State Queries
- Portfolio value (thread-safe)
- Current positions
- PnL calculation (total/unrealized)
- Engine status (running, thread alive)

## Technical Decisions

### Backtrader + FastAPI Integration
**Challenge**: Backtrader sync, FastAPI async
**Solution**: Separate thread for Cerebro, locks for state access

### Strategy Hot-Reload
**Challenge**: Backtrader doesn't support runtime strategy changes
**Solution**: Full engine restart (~2-5s downtime, accepted)

### Tinkoff Integration
**Challenge**: BackTraderTinkoff requires FinLabPy (complex)
**Solution**: Custom data feed using `tinkoff-investments` directly

### Single Cerebro Instance
**Rationale**: Single-user platform, simpler architecture
**Tradeoff**: All strategies share same data feed (acceptable for MVP)

### Daemon Thread
**Rationale**: Auto-cleanup on app shutdown
**Safety**: Graceful stop with 10s timeout in shutdown handler

## Limitations & Phase 7 TODOs

### Current (Phase 2)
- Paper mode only
- Historical data (30 days)
- Single instrument (SBER)
- No order/position persistence to DB
- No real-time streaming

### Phase 7 (Real Trading)
- Real order execution via Tinkoff API
- Order persistence (notify_order → DB)
- Position persistence (notify_trade → DB)
- Real-time data streaming
- Multiple instruments
- Risk management integration

## Testing

### Import Test
```bash
cd /Users/mkhroma/personal/algotrading/services/backend
source venv/bin/activate
python test_imports.py
```

### Full Test
See `/backend/PHASE2_VERIFICATION.md`

## Database Schema Used

### Strategy Model
- `id` (PK)
- `name` (unique)
- `class_name` (for dynamic import)
- `parameters` (JSONB)
- `is_active` (boolean)
- `trading_mode` ('paper' or 'real')

### Order/Position Models
- Ready but not used yet (Phase 7)

## API Examples

### Get Engine Status
```bash
curl http://localhost:8000/api/engine/status
```

Response:
```json
{
  "running": true,
  "portfolio_value": 100000.0,
  "cash": 98500.0,
  "positions_count": 1,
  "thread_alive": true
}
```

### Restart Engine (after strategy changes)
```bash
curl -X POST http://localhost:8000/api/engine/restart
```

Response:
```json
{
  "status": "success",
  "message": "Engine restarted successfully"
}
```

## Logging

All operations logged:
- Engine start/stop
- Strategy loading
- Cerebro thread lifecycle
- Trade execution
- Order status
- Portfolio value changes

Logger: `app.trading.*`

## Next Steps

1. Setup venv, install deps
2. Run seed script
3. Start backend
4. Test engine APIs
5. Verify logs
6. Add real-time data (Phase 3)
7. Add order/position persistence (Phase 4)
8. Add risk management (Phase 5)
9. Add frontend integration (Phase 6)
10. Add real trading mode (Phase 7)

## Questions/Unresolved

1. Tinkoff API token - need real token for live data?
2. Multiple instruments - single vs multiple Cerebro instances?
3. Strategy params validation - enforce schema?
4. Error recovery - restart on Tinkoff connection failure?
5. Historical data depth - 30 days sufficient?

## Resources

- Backtrader docs: https://www.backtrader.com/docu/
- Tinkoff Invest API: https://tinkoff.github.io/investAPI/
- tinkoff-investments: https://github.com/Tinkoff/invest-python
