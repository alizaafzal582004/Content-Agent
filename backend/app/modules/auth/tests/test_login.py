from httpx import AsyncClient
from sqlmodel.ext.asyncio.session import AsyncSession

from app.config.settings import settings
from app.modules.auth.helpers.tokens import decode_access_token
from app.modules.auth.tests.factories import DEFAULT_PASSWORD, create_user_in_db

URL = "/auth/login"


async def test_login_returns_bearer_token(client: AsyncClient, session: AsyncSession) -> None:
    user = await create_user_in_db(session, email="me@example.com")
    res = await client.post(URL, json={"email": "ME@example.com", "password": DEFAULT_PASSWORD})

    assert res.status_code == 200
    body = res.json()
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == settings.jwt_access_token_expire_minutes * 60
    assert body["expires_in"] == 7 * 24 * 60 * 60
    assert decode_access_token(body["access_token"]) == user.id
    assert "set-cookie" not in res.headers


async def test_login_wrong_password(client: AsyncClient, session: AsyncSession) -> None:
    await create_user_in_db(session, email="me@example.com")
    res = await client.post(URL, json={"email": "me@example.com", "password": "wrong-password"})
    assert res.status_code == 401
    assert res.json()["detail"] == "Incorrect email or password"
    assert res.headers["www-authenticate"] == "Bearer"


async def test_login_unknown_email_same_error(client: AsyncClient) -> None:
    res = await client.post(URL, json={"email": "nobody@example.com", "password": "whatever1"})
    assert res.status_code == 401
    assert res.json()["detail"] == "Incorrect email or password"


async def test_login_inactive_user_rejected(client: AsyncClient, session: AsyncSession) -> None:
    await create_user_in_db(session, email="off@example.com", is_active=False)
    res = await client.post(URL, json={"email": "off@example.com", "password": DEFAULT_PASSWORD})
    assert res.status_code == 401
    assert res.json()["detail"] == "Incorrect email or password"


async def test_login_invalid_payload(client: AsyncClient) -> None:
    res = await client.post(URL, json={"email": "me@example.com", "password": ""})
    assert res.status_code == 422


async def test_register_then_login_then_me(client: AsyncClient) -> None:
    creds = {"email": "flow@example.com", "password": "supersecret"}
    assert (await client.post("/auth/register", json=creds)).status_code == 201

    token = (await client.post(URL, json=creds)).json()["access_token"]
    me = await client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "flow@example.com"
