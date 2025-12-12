import pytest
from datetime import datetime, timedelta
from jose import jwt
from app.routers.auth import verify_telegram_auth, create_jwt
from app.config import settings
from app.models.users import User
import hashlib
import hmac


@pytest.mark.unit
def test_create_jwt():
    user_id = 123
    token = create_jwt(user_id)

    assert token is not None
    assert isinstance(token, str)

    payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
    assert payload['sub'] == str(user_id)
    assert 'exp' in payload


@pytest.mark.unit
def test_verify_telegram_auth_valid():
    bot_token = "test_bot_token"
    data = {
        'id': 123456,
        'first_name': 'Test',
        'auth_date': int(datetime.now().timestamp())
    }

    data_check_string = '\n'.join([f'{k}={v}' for k, v in sorted(data.items())])
    secret_key = hashlib.sha256(bot_token.encode()).digest()
    valid_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    data['hash'] = valid_hash

    assert verify_telegram_auth(data, bot_token) is True


@pytest.mark.unit
def test_verify_telegram_auth_invalid_hash():
    bot_token = "test_bot_token"
    data = {
        'id': 123456,
        'first_name': 'Test',
        'auth_date': int(datetime.now().timestamp()),
        'hash': 'invalid_hash'
    }

    assert verify_telegram_auth(data, bot_token) is False


@pytest.mark.skip(reason="SQLite in-memory DB sharing issue with TestClient")
@pytest.mark.unit
def test_telegram_auth_valid(client, test_db, monkeypatch):
    bot_token = "test_bot_token"
    monkeypatch.setattr('app.config.settings.TELEGRAM_BOT_TOKEN', bot_token)
    monkeypatch.setattr('app.routers.auth.settings.TELEGRAM_BOT_TOKEN', bot_token)

    auth_data = {
        'id': 999999,
        'first_name': 'TestUser',
        'username': 'testuser',
        'auth_date': int(datetime.now().timestamp())
    }

    data_check_string = '\n'.join([f'{k}={v}' for k, v in sorted(auth_data.items())])
    secret_key = hashlib.sha256(bot_token.encode()).digest()
    valid_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    auth_data['hash'] = valid_hash

    response = client.post('/api/v1/auth/telegram/webhook', json=auth_data)

    assert response.status_code == 200
    data = response.json()
    assert 'access_token' in data
    assert data['token_type'] == 'bearer'

    test_db.expire_all()
    user = test_db.query(User).filter(User.telegram_id == 999999).first()
    assert user is not None
    assert user.telegram_id == 999999


@pytest.mark.unit
def test_telegram_auth_invalid_hash(client, test_db):
    auth_data = {
        'id': 999999,
        'first_name': 'TestUser',
        'auth_date': int(datetime.now().timestamp()),
        'hash': 'invalid_hash_value'
    }

    response = client.post('/api/v1/auth/telegram/webhook', json=auth_data)

    assert response.status_code == 401
    assert 'Invalid Telegram authentication' in response.json()['detail']


@pytest.mark.skip(reason="SQLite in-memory DB sharing issue with TestClient")
@pytest.mark.unit
def test_telegram_auth_existing_user(client, test_db, monkeypatch):
    bot_token = "test_bot_token"
    monkeypatch.setattr('app.config.settings.TELEGRAM_BOT_TOKEN', bot_token)
    monkeypatch.setattr('app.routers.auth.settings.TELEGRAM_BOT_TOKEN', bot_token)

    existing_user = User(telegram_id=888888, last_login=datetime.utcnow())
    test_db.add(existing_user)
    test_db.commit()

    auth_data = {
        'id': 888888,
        'first_name': 'ExistingUser',
        'auth_date': int(datetime.now().timestamp())
    }

    data_check_string = '\n'.join([f'{k}={v}' for k, v in sorted(auth_data.items())])
    secret_key = hashlib.sha256(bot_token.encode()).digest()
    valid_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    auth_data['hash'] = valid_hash

    response = client.post('/api/v1/auth/telegram/webhook', json=auth_data)

    assert response.status_code == 200

    test_db.expire_all()
    users = test_db.query(User).filter(User.telegram_id == 888888).all()
    assert len(users) == 1


@pytest.mark.skip(reason="SQLite in-memory DB sharing issue with TestClient")
@pytest.mark.unit
def test_protected_endpoint_valid_token(client, auth_headers):
    response = client.get('/api/v1/me', headers=auth_headers)
    assert response.status_code == 200


@pytest.mark.unit
def test_protected_endpoint_no_token(client):
    response = client.get('/api/v1/me')
    assert response.status_code in [401, 403]


@pytest.mark.unit
def test_protected_endpoint_invalid_token(client):
    headers = {"Authorization": "Bearer invalid_token_here"}
    response = client.get('/api/v1/me', headers=headers)
    assert response.status_code == 401


@pytest.mark.unit
def test_protected_endpoint_expired_token(client, test_user):
    payload = {
        "sub": str(test_user),
        "exp": datetime.utcnow() - timedelta(hours=1)
    }
    expired_token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    headers = {"Authorization": f"Bearer {expired_token}"}

    response = client.get('/api/v1/me', headers=headers)
    assert response.status_code == 401
