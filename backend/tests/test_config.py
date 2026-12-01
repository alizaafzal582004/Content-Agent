import pytest
from pydantic import ValidationError
from sqlmodel.ext.asyncio.session import AsyncSession

from app.config import database
from app.config.settings import Settings


def test_settings_defaults_use_asyncmy() -> None:
    assert Settings(_env_file=None).database_url.startswith("mysql+asyncmy://")


def test_settings_read_env(monkeypatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "mysql+asyncmy://u:p@db:3306/x")
    monkeypatch.setenv("CORS_ORIGINS", '["https://a.example"]')
    s = Settings(_env_file=None)
    assert s.database_url == "mysql+asyncmy://u:p@db:3306/x"
    assert s.cors_origins == ["https://a.example"]


def test_engine_uses_asyncmy_driver() -> None:
    assert database.engine.dialect.driver == "asyncmy"


async def test_get_session_yields_async_session() -> None:
    gen = database.get_session()
    session = await anext(gen)  # no query runs, so no DB connection is opened
    assert isinstance(session, AsyncSession)
    await gen.aclose()


def test_jwt_settings_default_to_7_days() -> None:
    s = Settings(_env_file=None)
    assert s.jwt_algorithm == "HS256"
    assert s.jwt_access_token_expire_minutes == 7 * 24 * 60


def test_jwt_secret_is_required(monkeypatch) -> None:
    monkeypatch.delenv("JWT_SECRET_KEY")
    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_jwt_secret_too_short_rejected(monkeypatch) -> None:
    monkeypatch.setenv("JWT_SECRET_KEY", "short")
    with pytest.raises(ValidationError):
        Settings(_env_file=None)
