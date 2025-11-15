from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models import User


class UserService:
    @staticmethod
    async def get_or_create(session: AsyncSession, tenant_id: int, phone_number: str, name: Optional[str] = None) -> User:
        result = await session.execute(
            select(User).where(
                User.tenant_id == tenant_id,
                User.phone_number == phone_number
            )
        )
        user = result.scalar_one_or_none()
        
        if user is None:
            user = User(tenant_id=tenant_id, phone_number=phone_number, name=name)
            session.add(user)
            await session.commit()
            await session.refresh(user)
        else:
            if name and user.name != name:
                user.name = name
                await session.commit()
                await session.refresh(user)
        
        return user

    @staticmethod
    async def get_by_phone(session: AsyncSession, tenant_id: int, phone_number: str) -> Optional[User]:
        result = await session.execute(
            select(User).where(
                User.tenant_id == tenant_id,
                User.phone_number == phone_number
            )
        )
        return result.scalar_one_or_none()

