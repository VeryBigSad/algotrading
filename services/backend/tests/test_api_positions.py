import pytest
from datetime import datetime


@pytest.mark.unit
def test_get_positions_authenticated(client, auth_headers, mock_engine):
    mock_engine.get_positions.return_value = [
        {
            'ticker': 'SBER',
            'size': 10,
            'price': 250.0,
            'value': 2550.0
        }
    ]

    response = client.get('/api/v1/positions', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]['ticker'] == 'SBER'
    assert data[0]['quantity'] == 10
    assert data[0]['entry_price'] == 250.0


@pytest.mark.unit
def test_get_positions_unauthenticated(client, mock_engine):
    response = client.get('/api/v1/positions')
    assert response.status_code == 403


@pytest.mark.unit
def test_get_positions_invalid_token(client, mock_engine):
    headers = {"Authorization": "Bearer invalid_token"}
    response = client.get('/api/v1/positions', headers=headers)
    assert response.status_code == 401


@pytest.mark.unit
def test_get_positions_empty(client, auth_headers, mock_engine):
    mock_engine.get_positions.return_value = []

    response = client.get('/api/v1/positions', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data == []


@pytest.mark.unit
def test_get_positions_engine_not_running(client, auth_headers, mock_engine):
    mock_engine.is_running.return_value = False

    response = client.get('/api/v1/positions', headers=auth_headers)

    assert response.status_code == 503
    assert 'Trading engine not running' in response.json()['detail']


@pytest.mark.unit
def test_get_positions_with_strategy_filter(client, auth_headers, mock_engine):
    mock_engine.get_positions.return_value = [
        {
            'ticker': 'SBER',
            'size': 10,
            'price': 250.0,
            'value': 2550.0
        }
    ]

    response = client.get('/api/v1/positions?strategy_id=1', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.unit
def test_get_positions_multiple(client, auth_headers, mock_engine):
    mock_engine.get_positions.return_value = [
        {
            'ticker': 'SBER',
            'size': 10,
            'price': 250.0,
            'value': 2550.0
        },
        {
            'ticker': 'GAZP',
            'size': 5,
            'price': 150.0,
            'value': 755.0
        }
    ]

    response = client.get('/api/v1/positions', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]['ticker'] == 'SBER'
    assert data[1]['ticker'] == 'GAZP'


@pytest.mark.unit
def test_get_positions_engine_error(client, auth_headers, mock_engine):
    mock_engine.get_positions.side_effect = Exception("Engine error")

    response = client.get('/api/v1/positions', headers=auth_headers)

    assert response.status_code == 500
    assert 'Engine error' in response.json()['detail']
