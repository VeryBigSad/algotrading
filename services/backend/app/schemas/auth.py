from pydantic import BaseModel
from datetime import datetime


class TelegramAuthData(BaseModel):
    id: int
    first_name: str
    username: str | None = None
    photo_url: str | None = None
    auth_date: int
    hash: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: int
    telegram_id: int
    created_at: datetime
    last_login: datetime | None

    class Config:
        from_attributes = True
