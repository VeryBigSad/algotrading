import pytest
from datetime import datetime
from app.models.orders import Order


@pytest.mark.unit
def test_get_orders_authenticated(client, auth_headers, test_db, test_strategy, mock_engine):
    order1 = Order(
        strategy_id=test_strategy.id,
        ticker="SBER",
        order_type="market",
        side="buy",
        quantity=10,
        price=250.0,
        status="filled",
        filled_quantity=10,
        created_at=datetime.utcnow()
    )
    test_db.add(order1)
    test_db.commit()

    response = client.get('/api/v1/orders', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]['ticker'] == 'SBER'
    assert data[0]['side'] == 'buy'
    assert data[0]['quantity'] == 10


@pytest.mark.unit
def test_get_orders_unauthenticated(client, mock_engine):
    response = client.get('/api/v1/orders')
    assert response.status_code == 403


@pytest.mark.unit
def test_get_orders_with_pagination(client, auth_headers, test_db, test_strategy, mock_engine):
    for i in range(5):
        order = Order(
            strategy_id=test_strategy.id,
            ticker=f"TICKER{i}",
            order_type="market",
            side="buy",
            quantity=10,
            price=100.0 + i,
            status="filled"
        )
        test_db.add(order)
    test_db.commit()

    response = client.get('/api/v1/orders?limit=3&offset=0', headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3

    response = client.get('/api/v1/orders?limit=3&offset=3', headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


@pytest.mark.unit
def test_get_orders_with_strategy_filter(client, auth_headers, test_db, test_strategy, mock_engine):
    order1 = Order(
        strategy_id=test_strategy.id,
        ticker="SBER",
        order_type="market",
        side="buy",
        quantity=10,
        price=250.0,
        status="filled"
    )
    test_db.add(order1)
    test_db.commit()

    response = client.get(f'/api/v1/orders?strategy_id={test_strategy.id}', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]['ticker'] == 'SBER'


@pytest.mark.unit
def test_get_orders_with_status_filter(client, auth_headers, test_db, test_strategy, mock_engine):
    order1 = Order(
        strategy_id=test_strategy.id,
        ticker="SBER",
        order_type="market",
        side="buy",
        quantity=10,
        price=250.0,
        status="filled"
    )
    order2 = Order(
        strategy_id=test_strategy.id,
        ticker="GAZP",
        order_type="market",
        side="buy",
        quantity=5,
        price=150.0,
        status="pending"
    )
    test_db.add(order1)
    test_db.add(order2)
    test_db.commit()

    response = client.get('/api/v1/orders?status=filled', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]['ticker'] == 'SBER'
    assert data[0]['status'] == 'filled'


@pytest.mark.unit
def test_get_orders_empty(client, auth_headers, mock_engine):
    response = client.get('/api/v1/orders', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data == []


@pytest.mark.unit
def test_get_orders_multiple_filters(client, auth_headers, test_db, test_strategy, mock_engine):
    order1 = Order(
        strategy_id=test_strategy.id,
        ticker="SBER",
        order_type="market",
        side="buy",
        quantity=10,
        price=250.0,
        status="filled"
    )
    order2 = Order(
        strategy_id=test_strategy.id,
        ticker="GAZP",
        order_type="market",
        side="sell",
        quantity=5,
        price=150.0,
        status="pending"
    )
    test_db.add(order1)
    test_db.add(order2)
    test_db.commit()

    response = client.get(
        f'/api/v1/orders?strategy_id={test_strategy.id}&status=filled',
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]['ticker'] == 'SBER'


@pytest.mark.unit
def test_get_orders_ordering(client, auth_headers, test_db, test_strategy, mock_engine):
    order1 = Order(
        strategy_id=test_strategy.id,
        ticker="SBER",
        order_type="market",
        side="buy",
        quantity=10,
        price=250.0,
        status="filled",
        created_at=datetime(2024, 1, 1)
    )
    order2 = Order(
        strategy_id=test_strategy.id,
        ticker="GAZP",
        order_type="market",
        side="buy",
        quantity=5,
        price=150.0,
        status="filled",
        created_at=datetime(2024, 1, 2)
    )
    test_db.add(order1)
    test_db.add(order2)
    test_db.commit()

    response = client.get('/api/v1/orders', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]['ticker'] == 'GAZP'
