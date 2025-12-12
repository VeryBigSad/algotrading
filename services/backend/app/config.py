from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    DB_HOST: str = "localhost"
    DB_PORT: int = 5434
    DB_NAME: str = "algotrading"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "postgres"

    DB_TIMESERIES_HOST: str = "localhost"
    DB_TIMESERIES_PORT: int = 5433
    DB_TIMESERIES_NAME: str = "algotrading_timeseries"

    TINKOFF_API_TOKEN: str = "dummy_token_for_testing"

    JWT_SECRET: str = "dev-secret-key"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24

    TELEGRAM_BOT_TOKEN: str = "dummy_token"

    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    RISK_MAX_POSITION_SIZE: float = 100000.0
    RISK_MAX_DRAWDOWN_PERCENT: float = 10.0

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def database_url(self) -> str:
        return f"postgresql+psycopg2://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def database_url_async(self) -> str:
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def timeseries_database_url(self) -> str:
        return f"postgresql+psycopg2://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_TIMESERIES_HOST}:{self.DB_TIMESERIES_PORT}/{self.DB_TIMESERIES_NAME}"


settings = Settings()
