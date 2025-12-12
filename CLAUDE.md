# Algotrading Platform

Midfreq trading platform for Moscow Exchange futures.

## Architecture

### Frontend (Next.js)
- Auth via Telegram bot + JWT
- Dashboard для мониторинга позиций, P&L, стратегий
- UI для управления стратегиями (start/stop/configure)
- Polling для live updates (MVP approach, no WebSockets)

### Backend (Python)
Single application combining:
- **Backtrader** - core trading engine, strategy execution, backtesting
- **FastAPI** - REST API для frontend взаимодействия
- **Tinkoff Invest API** - data feeds, order execution

### Infrastructure
- **Database**:
  - PostgreSQL (main) - positions, orders, strategy configs, historical results
  - PostgreSQL (timeseries) - historical bars/ticks (8 years of data for backtesting)
- **Secrets**: .env files для API keys
- **Monitoring**: OpenTelemetry + Python logging → Grafana
- **Deployment**: Docker Compose на VPS

## Trading

### Modes
- **Paper trading** - симуляция без реальных денег
- **Real trading** - реальное исполнение на бирже

### Market
- Exchange: Moscow Exchange (MOEX)
- Instruments: futures available on MOEX
- Broker: Tinkoff Invest API

### Strategies
TBD, планируется изучение:
- Technical Analysis indicators
- ML models
- AI news analysis

### Risk Management
- Fixed stop-loss per position
- Position sizing (TBD implementation details)

## Data Flow

```
Tinkoff API → Backtrader → FastAPI → Next.js (polling)
                ↓
           PostgreSQL
           (main+ts)
                ↓
    OpenTelemetry → Grafana
```

Strategy state запрашивается напрямую из Backtrader через FastAPI (no caching).

## Development Notes

- Backtrader и FastAPI в одном Python приложении
- Docker Compose достаточно для pet project масштаба
- Focus на простоту и базовую функциональность сначала (MVP approach)
- Historical data: 8 years загружается из Tinkoff API для backtesting
- Strategy state: query Backtrader directly, no caching/persistence layer
- Order execution: TBD (sync vs async event-driven)
