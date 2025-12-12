import pytest
from datetime import datetime
from app.models.orders import Order


@pytest.mark.unit
def test_get_pnl_authenticated(client, auth_headers, mock_engine):
    mock_engine.get_pnl.return_value = {
        'portfolio_value': 110000.0,
        'cash': 90000.0,
        'unrealized_pnl': 10000.0,
        'total_pnl': 10000.0
    }

    response = client.get('/api/v1/pnl', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data['total_value'] == 110000.0
    assert data['realized_pnl'] == 10000.0
    assert data['unrealized_pnl'] == 10000.0


@pytest.mark.unit
def test_get_pnl_unauthenticated(client, mock_engine):
    response = client.get('/api/v1/pnl')
    assert response.status_code == 403


@pytest.mark.unit
def test_get_pnl_invalid_token(client, mock_engine):
    headers = {"Authorization": "Bearer invalid_token"}
    response = client.get('/api/v1/pnl', headers=headers)
    assert response.status_code == 401


@pytest.mark.unit
def test_get_pnl_engine_not_running(client, auth_headers, mock_engine):
    mock_engine.is_running.return_value = False

    response = client.get('/api/v1/pnl', headers=auth_headers)

    assert response.status_code == 503
    assert 'Trading engine not running' in response.json()['detail']


@pytest.mark.unit
def test_get_pnl_with_daily_realized(client, auth_headers, test_db, test_strategy, mock_engine):
    mock_engine.get_pnl.return_value = {
        'portfolio_value': 105000.0,
        'cash': 95000.0,
        'unrealized_pnl': 5000.0,
        'total_pnl': 5000.0
    }

    today = datetime.utcnow()
    order1 = Order(
        strategy_id=test_strategy.id,
        ticker="SBER",
        order_type="market",
        side="buy",
        quantity=10,
        price=250.0,
        filled_quantity=10,
        status="filled",
        filled_at=today
    )
    order2 = Order(
        strategy_id=test_strategy.id,
        ticker="SBER",
        order_type="market",
        side="sell",
        quantity=10,
        price=255.0,
        filled_quantity=10,
        status="filled",
        filled_at=today
    )
    test_db.add(order1)
    test_db.add(order2)
    test_db.commit()

    response = client.get('/api/v1/pnl', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert 'daily_pnl' in data


@pytest.mark.unit
def test_get_pnl_zero_values(client, auth_headers, mock_engine):
    mock_engine.get_pnl.return_value = {
        'portfolio_value': 0.0,
        'cash': 0.0,
        'unrealized_pnl': 0.0,
        'total_pnl': 0.0
    }

    response = client.get('/api/v1/pnl', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data['total_value'] == 0.0
    assert data['realized_pnl'] == 0.0
    assert data['unrealized_pnl'] == 0.0


@pytest.mark.unit
def test_get_pnl_negative_values(client, auth_headers, mock_engine):
    mock_engine.get_pnl.return_value = {
        'portfolio_value': 95000.0,
        'cash': 85000.0,
        'unrealized_pnl': -5000.0,
        'total_pnl': -5000.0
    }

    response = client.get('/api/v1/pnl', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data['total_value'] == 95000.0
    assert data['realized_pnl'] == -5000.0
    assert data['unrealized_pnl'] == -5000.0


@pytest.mark.unit
def test_get_pnl_engine_error(client, auth_headers, mock_engine):
    mock_engine.get_pnl.side_effect = Exception("Engine error")

    response = client.get('/api/v1/pnl', headers=auth_headers)

    assert response.status_code == 500
    assert 'Engine error' in response.json()['detail']
