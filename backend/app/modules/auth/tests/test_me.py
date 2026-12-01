from datetime import UTC, datetime, timedelta

import jwt
import pytest
from httpx import AsyncClient
from sqlmodel.ext.asyncio.session import AsyncSession

from app.config.settings import settings
from app.modules.auth.helpers.tokens import create_access_token
from app.modules.auth.tests.factories import create_user_in_db

URL = "/auth/me"


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


async def test_me_returns_current_user(client: AsyncClient, session: AsyncSession) -> None:
    user = await create_user_in_db(session, email="me@example.com", full_name="Me")
    token, _ = create_access_token(user.id)

    res = await client.get(URL, headers=bearer(token))
    assert res.status_code == 200
    body = res.json()
    assert body["id"] == user.id
    assert body["email"] == "me@example.com"
    assert body["full_name"] == "Me"
    assert "hashed_password" not in body


async def test_me_without_token(client: AsyncClient) -> None:
    res = await client.get(URL)
    assert res.status_code == 401
    assert res.json()["detail"] == "Not authenticated"
    assert res.headers["www-authenticate"] == "Bearer"


async def test_me_wrong_scheme(client: AsyncClient) -> None:
    res = await client.get(URL, headers={"Authorization": "Basic abc"})
    assert res.status_code == 401


async def test_me_expired_token(client: AsyncClient, session: AsyncSession) -> None:
    user = await create_user_in_db(session)
    old = datetime.now(UTC) - timedelta(days=8)  # older than the 7-day lifetime
    token, _ = create_access_token(user.id, now=old)

    res = await client.get(URL, headers=bearer(token))
    assert res.status_code == 401
    assert res.json()["detail"] == "Invalid or expired token"


@pytest.mark.parametrize(
    "token",
    [
        "not-a-jwt",
        jwt.encode({"sub": "1"}, "x" * 40, algorithm="HS256"),  # wrong key + missing claims
    ],
)
async def test_me_invalid_tokens(client: AsyncClient, token: str) -> None:
    res = await client.get(URL, headers=bearer(token))
    assert res.status_code == 401


async def test_me_token_for_deleted_user(client: AsyncClient, session: AsyncSession) -> None:
    user = await create_user_in_db(session)
    token, _ = create_access_token(user.id)
    await session.delete(user)
    await session.commit()

    res = await client.get(URL, headers=bearer(token))
    assert res.status_code == 401


async def test_me_token_for_inactive_user(client: AsyncClient, session: AsyncSession) -> None:
    user = await create_user_in_db(session, is_active=False)
    token, _ = create_access_token(user.id)
    res = await client.get(URL, headers=bearer(token))
    assert res.status_code == 401


async def test_me_rejects_non_access_token(client: AsyncClient, session: AsyncSession) -> None:
    user = await create_user_in_db(session)
    now = datetime.now(UTC)
    payload = {"sub": str(user.id), "type": "refresh", "iat": now, "exp": now + timedelta(hours=1)}
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)

    res = await client.get(URL, headers=bearer(token))
    assert res.status_code == 401
