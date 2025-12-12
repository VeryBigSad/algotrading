from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.orm import Session
from jose import jwt
from datetime import datetime, timedelta
import hashlib
import hmac
from app.config import settings
from app.database import get_db
from app.models.users import User
from app.schemas.auth import TelegramAuthData, TokenResponse

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


def verify_telegram_auth(data: dict, bot_token: str) -> bool:
    data_copy = data.copy()
    received_hash = data_copy.pop('hash')

    data_check_string = '\n'.join([f'{k}={v}' for k, v in sorted(data_copy.items())])
    secret_key = hashlib.sha256(bot_token.encode()).digest()
    calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()

    return calculated_hash == received_hash


def create_jwt(user_id: int) -> str:
    payload = {
        "sub": str(user_id),
        "exp": datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRATION_HOURS)
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


@router.post("/telegram/webhook", response_model=TokenResponse)
def telegram_auth(
    auth_data: TelegramAuthData,
    response: Response,
    db: Session = Depends(get_db)
):
    data_dict = {
        "id": auth_data.id,
        "first_name": auth_data.first_name,
        "auth_date": auth_data.auth_date,
        "hash": auth_data.hash
    }

    if auth_data.username:
        data_dict["username"] = auth_data.username
    if auth_data.photo_url:
        data_dict["photo_url"] = auth_data.photo_url

    if not verify_telegram_auth(data_dict, settings.TELEGRAM_BOT_TOKEN):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Telegram authentication"
        )

    user = db.query(User).filter(User.telegram_id == auth_data.id).first()

    if user:
        user.last_login = datetime.utcnow()
    else:
        user = User(telegram_id=auth_data.id, last_login=datetime.utcnow())
        db.add(user)

    db.commit()
    db.refresh(user)

    token = create_jwt(user.id)

    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=settings.JWT_EXPIRATION_HOURS * 3600,
        samesite="lax"
    )

    return TokenResponse(access_token=token)
