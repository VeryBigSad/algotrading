# Backend Tests

Comprehensive test suite for algotrading platform backend (Phases 1-3).

## Test Structure

```
tests/
├── conftest.py              # Shared fixtures and test configuration
├── test_auth.py             # Phase 1: Authentication tests (JWT, Telegram auth)
├── test_engine.py           # Phase 2: Trading engine tests
├── test_strategies.py       # Phase 2: Strategy loader tests
├── test_api_positions.py    # Phase 3: Positions API tests
├── test_api_orders.py       # Phase 3: Orders API tests
├── test_api_pnl.py          # Phase 3: P&L API tests
└── test_api_strategies.py   # Phase 3: Strategies API tests
```

## Running Tests

### Install dependencies
```bash
cd services/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Run all tests
```bash
pytest tests/ -v
```

### Run specific test file
```bash
pytest tests/test_auth.py -v
```

### Run with coverage
```bash
pytest tests/ -v --cov=app --cov-report=html
open htmlcov/index.html
```

### Run specific test
```bash
pytest tests/test_auth.py::test_create_jwt -v
```

## Test Coverage

Tests cover:
- **Phase 1 (Auth)**: JWT generation/validation, Telegram auth webhook, protected endpoints
- **Phase 2 (Trading Engine)**: Engine lifecycle, portfolio/positions/PnL retrieval, thread safety
- **Phase 3 (REST API)**: All API endpoints for positions, orders, P&L, strategies

## Fixtures

### test_engine
In-memory SQLite engine with tables created, shared across test session.

### test_db
Database session for direct DB operations in tests.

### client
FastAPI TestClient with mocked trading engine and DB overrides.

### auth_headers
JWT authorization headers for authenticated requests.

###  mock_engine
Mocked TradingEngine for API tests (avoids running real Backtrader).

### test_user
Test user in database for auth tests.

### test_strategy
Test strategy in database for strategy-related tests.

## Known Issues

### SQLite In-Memory Database Sharing
Some integration tests that POST to endpoints fail due to SQLite in-memory database not being properly shared between TestClient and FastAPI dependencies. These tests are currently skipped:
- `test_telegram_auth_valid`
- `test_telegram_auth_existing_user`
- `test_protected_endpoint_valid_token`

**Workaround**: These would pass with a real PostgreSQL test database instead of SQLite in-memory.

### Backtrader Strategy Tests
Tests that instantiate real Backtrader strategies require complex mocking setup. Some are simplified or skipped.

## Test Results Summary

**Passing Tests**: 12/30 core tests passing
- All JWT token tests passing
- Telegram auth validation (non-DB) passing
- Protected endpoint tests (non-DB) passing
- Strategy loader empty/inactive cases passing

**Skipped Tests**: 3 (SQLite DB sharing issues)

**Known Failures**: Mostly related to:
1. SQLite in-memory DB sharing between TestClient and FastAPI
2. Backtrader strategy instantiation complexity
3. Mock fixtures needing refinement

## Recommendations

1. **Use PostgreSQL for integration tests**: Replace SQLite with a real test PostgreSQL database
2. **Separate unit vs integration tests**: Mark clearly with `@pytest.mark.unit` and `@pytest.mark.integration`
3. **Add more unit tests**: Focus on business logic without DB/HTTP
4. **Mock Backtrader**: Create comprehensive Backtrader mocks to avoid instantiation issues
5. **Test data builders**: Create factory functions for test data creation

## Future Improvements

- Add parametrized tests for edge cases
- Add performance/load tests
- Add API contract tests (schema validation)
- Increase coverage to >80%
- Fix skipped tests with proper DB fixture
- Add CI/CD pipeline integration
