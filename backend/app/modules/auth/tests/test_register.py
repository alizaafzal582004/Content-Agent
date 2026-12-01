import pytest
from httpx import AsyncClient
from sqlmodel.ext.asyncio.session import AsyncSession

from app.modules.auth.helpers.passwords import verify_password
from app.modules.auth.services.get_user import get_user_by_email

URL = "/auth/register"


async def test_register_creates_user(client: AsyncClient, session: AsyncSession) -> None:
    payload = {"email": "New@Example.com", "password": "supersecret", "full_name": "  Ada  "}
    res = await client.post(URL, json=payload)

    assert res.status_code == 201
    body = res.json()
    assert body["email"] == "new@example.com"
    assert body["full_name"] == "Ada"
    assert body["is_active"] is True
    assert isinstance(body["id"], int)
    assert "password" not in body and "hashed_password" not in body

    user = await get_user_by_email(session, "new@example.com")
    assert user is not None
    assert user.hashed_password != "supersecret"
    assert verify_password("supersecret", user.hashed_password)


async def test_register_without_full_name(client: AsyncClient) -> None:
    res = await client.post(URL, json={"email": "a@example.com", "password": "supersecret"})
    assert res.status_code == 201
    assert res.json()["full_name"] is None


async def test_register_blank_full_name_becomes_null(client: AsyncClient) -> None:
    payload = {"email": "b@example.com", "password": "supersecret", "full_name": "   "}
    res = await client.post(URL, json=payload)
    assert res.json()["full_name"] is None


async def test_register_duplicate_email_case_insensitive(client: AsyncClient) -> None:
    await client.post(URL, json={"email": "dup@example.com", "password": "supersecret"})
    res = await client.post(URL, json={"email": "DUP@example.com", "password": "othersecret"})
    assert res.status_code == 409
    assert res.json()["detail"] == "Email already registered"


@pytest.mark.parametrize(
    "payload",
    [
        {"email": "not-an-email", "password": "supersecret"},
        {"email": "c@example.com", "password": "short"},
        {"email": "c@example.com", "password": "x" * 129},
        {"email": "c@example.com"},
        {"password": "supersecret"},
    ],
)
async def test_register_invalid_payload(client: AsyncClient, payload: dict) -> None:
    res = await client.post(URL, json=payload)
    assert res.status_code == 422
