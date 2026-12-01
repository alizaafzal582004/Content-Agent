from datetime import UTC, datetime, timedelta

import jwt

from app.config.settings import settings

TOKEN_TYPE_ACCESS = "access"


class InvalidTokenError(Exception):
    """Token is malformed, tampered with, expired, or of the wrong type."""


def create_access_token(user_id: int, *, now: datetime | None = None) -> tuple[str, int]:
    """Return (token, lifetime in seconds)."""
    issued_at = now or datetime.now(UTC)
    lifetime = timedelta(minutes=settings.jwt_access_token_expire_minutes)
    payload = {
        "sub": str(user_id),
        "type": TOKEN_TYPE_ACCESS,
        "iat": issued_at,
        "exp": issued_at + lifetime,
    }
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return token, int(lifetime.total_seconds())


def decode_access_token(token: str) -> int:
    """Validate the token and return the user id it was issued for."""
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
            options={"require": ["sub", "exp", "iat", "type"]},
        )
    except jwt.PyJWTError as exc:
        raise InvalidTokenError(str(exc)) from exc

    if payload["type"] != TOKEN_TYPE_ACCESS:
        raise InvalidTokenError("Not an access token")
    try:
        return int(payload["sub"])
    except (TypeError, ValueError) as exc:
        raise InvalidTokenError("Invalid subject") from exc
