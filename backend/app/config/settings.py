from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Content Agent API"
    debug: bool = False
    host: str = "127.0.0.1"
    port: int = 8000
    database_url: str = "mysql+asyncmy://root:password@localhost:3306/content_agent"
    cors_origins: list[str] = ["http://localhost:3000"]

    # JWT auth (Bearer tokens, no cookies). Secret is required — set JWT_SECRET_KEY in .env.
    jwt_secret_key: str = Field(min_length=32)
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = Field(default=60 * 24 * 7, gt=0)  # 7 days


settings = Settings()
