from fastapi import HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession

from app.modules.auth.models.db_models import User
from app.modules.auth.models.request_models import LoginRequest, RegisterRequest
from app.modules.auth.models.response_models import TokenResponse, UserResponse
from app.modules.auth.services.create_user import EmailAlreadyRegisteredError, create_user
from app.modules.auth.services.login_user import InvalidCredentialsError, login_user


async def register(session: AsyncSession, data: RegisterRequest) -> UserResponse:
    try:
        user = await create_user(session, data)
    except EmailAlreadyRegisteredError:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered") from None
    return UserResponse.model_validate(user)


async def login(session: AsyncSession, data: LoginRequest) -> TokenResponse:
    try:
        return await login_user(session, data)
    except InvalidCredentialsError:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        ) from None


def me(user: User) -> UserResponse:
    return UserResponse.model_validate(user)
