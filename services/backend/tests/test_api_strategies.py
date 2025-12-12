import pytest
from app.models.strategies import Strategy


@pytest.mark.unit
def test_list_strategies_authenticated(client, auth_headers, test_db, test_strategy, mock_engine):
    response = client.get('/api/v1/strategies', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]['name'] == 'TestStrategy'
    assert data[0]['is_active'] is False


@pytest.mark.unit
def test_list_strategies_unauthenticated(client, mock_engine):
    response = client.get('/api/v1/strategies')
    assert response.status_code == 403


@pytest.mark.unit
def test_list_strategies_empty(client, auth_headers, test_db, mock_engine):
    response = client.get('/api/v1/strategies', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data == []


@pytest.mark.unit
def test_create_strategy_authenticated(client, auth_headers, test_db, mock_engine):
    strategy_data = {
        "name": "NewStrategy",
        "class_name": "TestStrategy",
        "parameters": {"fast_period": 10, "slow_period": 30},
        "trading_mode": "paper",
        "description": "New test strategy"
    }

    response = client.post('/api/v1/strategies', json=strategy_data, headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data['name'] == 'NewStrategy'
    assert data['class_name'] == 'TestStrategy'
    assert data['is_active'] is False
    assert data['trading_mode'] == 'paper'

    strategy = test_db.query(Strategy).filter(Strategy.name == 'NewStrategy').first()
    assert strategy is not None


@pytest.mark.unit
def test_create_strategy_duplicate_name(client, auth_headers, test_db, test_strategy, mock_engine):
    strategy_data = {
        "name": "TestStrategy",
        "class_name": "TestStrategy",
        "parameters": {},
        "trading_mode": "paper"
    }

    response = client.post('/api/v1/strategies', json=strategy_data, headers=auth_headers)

    assert response.status_code == 400
    assert 'already exists' in response.json()['detail']


@pytest.mark.unit
def test_update_strategy_authenticated(client, auth_headers, test_db, test_strategy, mock_engine):
    update_data = {
        "parameters": {"fast_period": 15, "slow_period": 35},
        "description": "Updated description"
    }

    response = client.patch(f'/api/v1/strategies/{test_strategy.id}', json=update_data, headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data['parameters']['fast_period'] == 15
    assert data['description'] == 'Updated description'

    test_db.refresh(test_strategy)
    assert test_strategy.parameters['fast_period'] == 15


@pytest.mark.unit
def test_update_strategy_not_found(client, auth_headers, mock_engine):
    update_data = {"description": "New description"}

    response = client.patch('/api/v1/strategies/99999', json=update_data, headers=auth_headers)

    assert response.status_code == 404
    assert 'not found' in response.json()['detail']


@pytest.mark.unit
def test_start_strategy_authenticated(client, auth_headers, test_db, test_strategy, mock_engine):
    response = client.post(f'/api/v1/strategies/{test_strategy.id}/start', headers=auth_headers)

    assert response.status_code == 200
    assert 'started' in response.json()['message']

    test_db.refresh(test_strategy)
    assert test_strategy.is_active is True
    mock_engine.restart.assert_called_once()


@pytest.mark.unit
def test_start_strategy_already_active(client, auth_headers, test_db, test_strategy, mock_engine):
    test_strategy.is_active = True
    test_db.commit()

    response = client.post(f'/api/v1/strategies/{test_strategy.id}/start', headers=auth_headers)

    assert response.status_code == 400
    assert 'already active' in response.json()['detail']


@pytest.mark.unit
def test_start_strategy_not_found(client, auth_headers, mock_engine):
    response = client.post('/api/v1/strategies/99999/start', headers=auth_headers)

    assert response.status_code == 404
    assert 'not found' in response.json()['detail']


@pytest.mark.unit
def test_stop_strategy_authenticated(client, auth_headers, test_db, test_strategy, mock_engine):
    test_strategy.is_active = True
    test_db.commit()

    response = client.post(f'/api/v1/strategies/{test_strategy.id}/stop', headers=auth_headers)

    assert response.status_code == 200
    assert 'stopped' in response.json()['message']

    test_db.refresh(test_strategy)
    assert test_strategy.is_active is False
    mock_engine.restart.assert_called_once()


@pytest.mark.unit
def test_stop_strategy_not_active(client, auth_headers, test_db, test_strategy, mock_engine):
    test_strategy.is_active = False
    test_db.commit()

    response = client.post(f'/api/v1/strategies/{test_strategy.id}/stop', headers=auth_headers)

    assert response.status_code == 400
    assert 'not active' in response.json()['detail']


@pytest.mark.unit
def test_stop_strategy_not_found(client, auth_headers, mock_engine):
    response = client.post('/api/v1/strategies/99999/stop', headers=auth_headers)

    assert response.status_code == 404
    assert 'not found' in response.json()['detail']


@pytest.mark.unit
def test_delete_strategy_authenticated(client, auth_headers, test_db, test_strategy, mock_engine):
    strategy_id = test_strategy.id

    response = client.delete(f'/api/v1/strategies/{strategy_id}', headers=auth_headers)

    assert response.status_code == 200
    assert 'deleted' in response.json()['message']

    strategy = test_db.query(Strategy).filter(Strategy.id == strategy_id).first()
    assert strategy is None


@pytest.mark.unit
def test_delete_strategy_active(client, auth_headers, test_db, test_strategy, mock_engine):
    test_strategy.is_active = True
    test_db.commit()

    response = client.delete(f'/api/v1/strategies/{test_strategy.id}', headers=auth_headers)

    assert response.status_code == 400
    assert 'Cannot delete active strategy' in response.json()['detail']


@pytest.mark.unit
def test_delete_strategy_not_found(client, auth_headers, mock_engine):
    response = client.delete('/api/v1/strategies/99999', headers=auth_headers)

    assert response.status_code == 404
    assert 'not found' in response.json()['detail']


@pytest.mark.unit
def test_list_strategies_multiple(client, auth_headers, test_db, mock_engine):
    strategy1 = Strategy(
        name="Strategy1",
        class_name="TestStrategy",
        parameters={},
        is_active=True
    )
    strategy2 = Strategy(
        name="Strategy2",
        class_name="TestStrategy",
        parameters={},
        is_active=False
    )
    test_db.add(strategy1)
    test_db.add(strategy2)
    test_db.commit()

    response = client.get('/api/v1/strategies', headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
