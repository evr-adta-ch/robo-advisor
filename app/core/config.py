from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # App
    APP_NAME: str = "Robo-Advisor API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"

    # Database
    DATABASE_URL: str = "postgresql://robo_user:robo_pass@localhost:5432/robo_advisor"

    # Postgres vars (used by docker-compose, declared here to avoid validation errors)
    POSTGRES_USER: str = "robo_user"
    POSTGRES_PASSWORD: str = "robo_pass"
    POSTGRES_DB: str = "robo_advisor"

    # Security
    SECRET_KEY: str = "supersecretkey_change_in_production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24h

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


settings = Settings()
