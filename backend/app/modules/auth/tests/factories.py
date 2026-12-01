import factory
from sqlmodel.ext.asyncio.session import AsyncSession

from app.modules.auth.helpers.passwords import hash_password
from app.modules.auth.models.db_models import User

DEFAULT_PASSWORD = "correct-horse-battery"
_DEFAULT_HASH = hash_password(DEFAULT_PASSWORD)  # hash once; argon2 is deliberately slow


class UserFactory(factory.Factory):
    class Meta:
        model = User

    email = factory.Sequence(lambda n: f"user{n}@example.com")
    hashed_password = _DEFAULT_HASH
    full_name = factory.Faker("name")
    is_active = True


async def create_user_in_db(session: AsyncSession, **kwargs: object) -> User:
    user = UserFactory.build(**kwargs)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user
