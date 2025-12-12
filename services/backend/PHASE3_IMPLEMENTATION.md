# Phase 3: REST API Implementation

## Summary
Implemented FastAPI endpoints for trading operations. All endpoints under `/api/v1/` prefix, JWT protected.

## Files Created

### Schemas
- `app/schemas/trading.py` - Pydantic models:
  - PositionResponse
  - OrderResponse
  - PnLResponse
  - StrategyResponse
  - StrategyCreate
  - StrategyUpdate

### Routers
- `app/routers/positions.py` - Position management
- `app/routers/orders.py` - Order history
- `app/routers/pnl.py` - P&L calculations
- `app/routers/strategies.py` - Strategy CRUD + start/stop

### Test
- `test_api.sh` - cURL test script

## Files Modified
- `app/main.py` - Added router imports and mounts
- `app/routers/__init__.py` - Export new routers

## API Endpoints

### Positions
- `GET /api/v1/positions` - List current positions
  - Query params: strategy_id (optional)
  - Returns: List[PositionResponse]

### Orders
- `GET /api/v1/orders` - List orders (DB only, no live orders)
  - Query params: strategy_id, status, limit, offset
  - Returns: List[OrderResponse]

### P&L
- `GET /api/v1/pnl` - Portfolio P&L
  - Returns: PnLResponse with total_value, realized_pnl, unrealized_pnl, daily_pnl

### Strategies
- `GET /api/v1/strategies` - List all strategies
- `POST /api/v1/strategies` - Create strategy
- `PATCH /api/v1/strategies/{id}` - Update strategy
- `POST /api/v1/strategies/{id}/start` - Activate + restart engine
- `POST /api/v1/strategies/{id}/stop` - Deactivate + restart engine
- `DELETE /api/v1/strategies/{id}` - Delete (only if inactive)

## Engine Integration

Routers query TradingEngine singleton via `get_trading_engine()`:
- `get_positions()` - Live positions from Backtrader
- `get_pnl()` - Portfolio metrics
- `restart()` - Reload strategies (blocking, ~2-5s)

## Error Handling

- 401: Unauthorized (JWT middleware)
- 400: Bad request (validation, business logic)
- 404: Not found (strategy/order/position)
- 500: Server error (DB/engine errors)
- 503: Service unavailable (engine not running)

## Logging

Structured logging on all endpoints:
- User actions logged
- Engine operations logged
- Errors logged with stack traces

## Testing

```bash
# Set JWT token
export JWT_TOKEN="your_token"

# Run test script
./test_api.sh
```

Or manual:
```bash
TOKEN="your_token"

# List strategies
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/v1/strategies

# Create strategy
curl -X POST -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Test","class_name":"TestStrategy","parameters":{}}' \
  http://localhost:8000/api/v1/strategies

# Get positions
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/v1/positions

# Get P&L
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/api/v1/pnl

# Start strategy
curl -X POST -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/v1/strategies/1/start
```

## Implementation Notes

1. **Orders endpoint**: Only returns DB orders. Engine doesn't expose live orders yet.
2. **Daily P&L**: Calculated from today's filled orders in DB.
3. **Strategy restart**: Blocking operation (~2-5s), triggers engine.restart().
4. **No caching**: All queries hit engine directly per architecture plan.
5. **Concise code**: No unnecessary comments, minimal logging.

## Next Steps (Phase 4+)

- Add WebSocket support for live updates
- Implement order execution endpoints
- Add backtest endpoints
- Historical data API
- Strategy backtesting results
