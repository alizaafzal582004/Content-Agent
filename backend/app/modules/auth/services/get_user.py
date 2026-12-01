from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.modules.auth.models.db_models import User


async def get_user_by_id(session: AsyncSession, user_id: int) -> User | None:
    return await session.get(User, user_id)


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    result = await session.exec(select(User).where(User.email == email.strip().lower()))
    return result.first()
