# Phase 3 API Examples

All requests require JWT authentication:
```
Authorization: Bearer <your_jwt_token>
```

## Positions

### GET /api/v1/positions

**Request:**
```bash
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/positions"
```

**Response:** `200 OK`
```json
[
  {
    "ticker": "SBER",
    "quantity": 100.0,
    "entry_price": 250.50,
    "current_price": 255.30,
    "unrealized_pnl": 480.0,
    "opened_at": "2025-12-13T10:30:00Z"
  }
]
```

### GET /api/v1/positions?strategy_id=1

**Request:**
```bash
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/positions?strategy_id=1"
```

## Orders

### GET /api/v1/orders

**Request:**
```bash
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/orders?limit=10&offset=0"
```

**Response:** `200 OK`
```json
[
  {
    "id": 42,
    "ticker": "SBER",
    "order_type": "market",
    "side": "buy",
    "quantity": 100.0,
    "price": 250.50,
    "filled_quantity": 100.0,
    "status": "filled",
    "created_at": "2025-12-13T10:30:00Z",
    "filled_at": "2025-12-13T10:30:05Z"
  }
]
```

### GET /api/v1/orders with filters

**Request:**
```bash
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/orders?strategy_id=1&status=filled&limit=5"
```

## P&L

### GET /api/v1/pnl

**Request:**
```bash
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/pnl"
```

**Response:** `200 OK`
```json
{
  "total_value": 105420.50,
  "realized_pnl": 4200.30,
  "unrealized_pnl": 1220.20,
  "daily_pnl": 820.50
}
```

## Strategies

### GET /api/v1/strategies

**Request:**
```bash
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/strategies"
```

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "name": "SMA Crossover",
    "class_name": "SMACrossoverStrategy",
    "parameters": {
      "fast_period": 10,
      "slow_period": 30
    },
    "is_active": true,
    "trading_mode": "paper",
    "description": "Simple moving average crossover strategy",
    "created_at": "2025-12-13T10:00:00Z",
    "updated_at": "2025-12-13T11:30:00Z"
  },
  {
    "id": 2,
    "name": "RSI Mean Reversion",
    "class_name": "RSIStrategy",
    "parameters": {
      "period": 14,
      "oversold": 30,
      "overbought": 70
    },
    "is_active": false,
    "trading_mode": "paper",
    "description": null,
    "created_at": "2025-12-13T09:00:00Z",
    "updated_at": null
  }
]
```

### POST /api/v1/strategies

**Request:**
```bash
curl -X POST \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Momentum Strategy",
    "class_name": "MomentumStrategy",
    "parameters": {
      "lookback": 20,
      "threshold": 0.02
    },
    "trading_mode": "paper",
    "description": "Momentum-based trading strategy"
  }' \
  "http://localhost:8000/api/v1/strategies"
```

**Response:** `200 OK`
```json
{
  "id": 3,
  "name": "Momentum Strategy",
  "class_name": "MomentumStrategy",
  "parameters": {
    "lookback": 20,
    "threshold": 0.02
  },
  "is_active": false,
  "trading_mode": "paper",
  "description": "Momentum-based trading strategy",
  "created_at": "2025-12-13T12:00:00Z",
  "updated_at": null
}
```

**Error:** `400 Bad Request`
```json
{
  "detail": "Strategy name already exists"
}
```

### PATCH /api/v1/strategies/{id}

**Request:**
```bash
curl -X PATCH \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "parameters": {
      "lookback": 30,
      "threshold": 0.03
    },
    "description": "Updated momentum strategy with new params"
  }' \
  "http://localhost:8000/api/v1/strategies/3"
```

**Response:** `200 OK`
```json
{
  "id": 3,
  "name": "Momentum Strategy",
  "class_name": "MomentumStrategy",
  "parameters": {
    "lookback": 30,
    "threshold": 0.03
  },
  "is_active": false,
  "trading_mode": "paper",
  "description": "Updated momentum strategy with new params",
  "created_at": "2025-12-13T12:00:00Z",
  "updated_at": "2025-12-13T12:15:00Z"
}
```

**Error:** `404 Not Found`
```json
{
  "detail": "Strategy not found"
}
```

### POST /api/v1/strategies/{id}/start

**Request:**
```bash
curl -X POST \
  -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/strategies/3/start"
```

**Response:** `200 OK`
```json
{
  "message": "Strategy started, engine restarted"
}
```

**Error:** `400 Bad Request`
```json
{
  "detail": "Strategy already active"
}
```

**Error:** `404 Not Found`
```json
{
  "detail": "Strategy not found"
}
```

### POST /api/v1/strategies/{id}/stop

**Request:**
```bash
curl -X POST \
  -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/strategies/3/stop"
```

**Response:** `200 OK`
```json
{
  "message": "Strategy stopped, engine restarted"
}
```

**Error:** `400 Bad Request`
```json
{
  "detail": "Strategy not active"
}
```

### DELETE /api/v1/strategies/{id}

**Request:**
```bash
curl -X DELETE \
  -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/strategies/3"
```

**Response:** `200 OK`
```json
{
  "message": "Strategy deleted"
}
```

**Error:** `400 Bad Request`
```json
{
  "detail": "Cannot delete active strategy"
}
```

**Error:** `404 Not Found`
```json
{
  "detail": "Strategy not found"
}
```

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Invalid token"
}
```

### 503 Service Unavailable
```json
{
  "detail": "Trading engine not running"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Database error"
}
```

## Authentication Flow

### 1. Get JWT Token
```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{
    "telegram_id": 123456789,
    "token": "your_telegram_bot_token"
  }' \
  "http://localhost:8000/auth/login"
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 2. Use Token in Requests
```bash
export TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/strategies"
```

## Complete Example: Create and Start Strategy

```bash
# 1. Login and get token
TOKEN=$(curl -s -X POST \
  -H "Content-Type: application/json" \
  -d '{"telegram_id": 123456789, "token": "bot_token"}' \
  "http://localhost:8000/auth/login" | jq -r .access_token)

# 2. List existing strategies
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/strategies"

# 3. Create new strategy
STRATEGY_ID=$(curl -s -X POST \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Strategy",
    "class_name": "TestStrategy",
    "parameters": {"period": 20},
    "trading_mode": "paper"
  }' \
  "http://localhost:8000/api/v1/strategies" | jq -r .id)

# 4. Start strategy
curl -X POST \
  -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/strategies/${STRATEGY_ID}/start"

# 5. Check positions
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/positions"

# 6. Check P&L
curl -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/pnl"

# 7. Stop strategy
curl -X POST \
  -H "Authorization: Bearer $TOKEN" \
  "http://localhost:8000/api/v1/strategies/${STRATEGY_ID}/stop"
```
