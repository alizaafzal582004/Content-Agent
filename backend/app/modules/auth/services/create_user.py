from sqlalchemy.exc import IntegrityError
from sqlmodel.ext.asyncio.session import AsyncSession

from app.modules.auth.helpers.passwords import hash_password
from app.modules.auth.models.db_models import User
from app.modules.auth.models.request_models import RegisterRequest
from app.modules.auth.services.get_user import get_user_by_email


class EmailAlreadyRegisteredError(Exception):
    pass


async def create_user(session: AsyncSession, data: RegisterRequest) -> User:
    if await get_user_by_email(session, data.email) is not None:
        raise EmailAlreadyRegisteredError(data.email)

    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
    )
    session.add(user)
    try:
        await session.commit()
    except IntegrityError as exc:  # concurrent registration with the same email
        await session.rollback()
        raise EmailAlreadyRegisteredError(data.email) from exc
    await session.refresh(user)
    return user
