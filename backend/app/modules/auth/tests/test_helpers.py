from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.config.settings import settings
from app.modules.auth.helpers.passwords import hash_password, verify_password
from app.modules.auth.helpers.tokens import (
    InvalidTokenError,
    create_access_token,
    decode_access_token,
)


def _encode(payload: dict, key: str | None = None) -> str:
    return jwt.encode(payload, key or settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


class TestPasswords:
    def test_hash_is_argon2_and_salted(self) -> None:
        h1, h2 = hash_password("secret123"), hash_password("secret123")
        assert h1.startswith("$argon2")
        assert h1 != h2

    def test_verify(self) -> None:
        h = hash_password("secret123")
        assert verify_password("secret123", h) is True
        assert verify_password("wrong", h) is False

    def test_verify_garbage_hash_returns_false(self) -> None:
        assert verify_password("secret123", "not-a-hash") is False


class TestTokens:
    def test_round_trip(self) -> None:
        token, expires_in = create_access_token(42)
        assert decode_access_token(token) == 42
        assert expires_in == 7 * 24 * 60 * 60

    def test_claims(self) -> None:
        now = datetime(2026, 1, 1, tzinfo=UTC)
        token, _ = create_access_token(5, now=now)
        claims = jwt.decode(
            token, settings.jwt_secret_key, algorithms=["HS256"], options={"verify_exp": False}
        )
        assert claims["sub"] == "5"
        assert claims["type"] == "access"
        assert claims["exp"] - claims["iat"] == 7 * 24 * 60 * 60

    def test_expired(self) -> None:
        token, _ = create_access_token(1, now=datetime.now(UTC) - timedelta(days=7, seconds=1))
        with pytest.raises(InvalidTokenError):
            decode_access_token(token)

    def test_tampered_signature(self) -> None:
        token, _ = create_access_token(1)
        forged = _encode(jwt.decode(token, options={"verify_signature": False}), key="y" * 40)
        with pytest.raises(InvalidTokenError):
            decode_access_token(forged)

    def test_alg_none_rejected(self) -> None:
        now = datetime.now(UTC)
        payload = {"sub": "1", "type": "access", "iat": now, "exp": now + timedelta(hours=1)}
        token = jwt.encode(payload, None, algorithm="none")
        with pytest.raises(InvalidTokenError):
            decode_access_token(token)

    @pytest.mark.parametrize("missing", ["sub", "exp", "iat", "type"])
    def test_missing_claim(self, missing: str) -> None:
        now = datetime.now(UTC)
        payload = {"sub": "1", "type": "access", "iat": now, "exp": now + timedelta(hours=1)}
        del payload[missing]
        with pytest.raises(InvalidTokenError):
            decode_access_token(_encode(payload))

    def test_non_integer_subject(self) -> None:
        now = datetime.now(UTC)
        payload = {"sub": "abc", "type": "access", "iat": now, "exp": now + timedelta(hours=1)}
        with pytest.raises(InvalidTokenError):
            decode_access_token(_encode(payload))
