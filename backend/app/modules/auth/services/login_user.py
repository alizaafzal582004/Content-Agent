from sqlmodel.ext.asyncio.session import AsyncSession

from app.modules.auth.helpers.passwords import DUMMY_HASH, verify_password
from app.modules.auth.helpers.tokens import create_access_token
from app.modules.auth.models.request_models import LoginRequest
from app.modules.auth.models.response_models import TokenResponse
from app.modules.auth.services.get_user import get_user_by_email


class InvalidCredentialsError(Exception):
    """Wrong email or password, or inactive account (deliberately indistinguishable)."""


async def login_user(session: AsyncSession, data: LoginRequest) -> TokenResponse:
    user = await get_user_by_email(session, data.email)
    if user is None:
        verify_password(data.password, DUMMY_HASH)  # equalize timing
        raise InvalidCredentialsError
    if not verify_password(data.password, user.hashed_password) or not user.is_active:
        raise InvalidCredentialsError

    token, expires_in = create_access_token(user.id)
    return TokenResponse(access_token=token, expires_in=expires_in)
