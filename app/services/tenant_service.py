from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models import Tenant, TenantConfiguration


class TenantService:
    @staticmethod
    async def get_by_id(session: AsyncSession, tenant_id: int) -> Optional[Tenant]:
        result = await session.execute(select(Tenant).where(Tenant.id == tenant_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_domain(session: AsyncSession, domain: str) -> Optional[Tenant]:
        result = await session.execute(select(Tenant).where(Tenant.domain == domain))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_phone_number(session: AsyncSession, phone_number: str) -> Optional[Tenant]:
        from app.db.models import User
        result = await session.execute(
            select(Tenant)
            .join(User)
            .where(User.phone_number == phone_number)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_configuration(session: AsyncSession, tenant_id: int) -> Optional[TenantConfiguration]:
        result = await session.execute(
            select(TenantConfiguration).where(TenantConfiguration.tenant_id == tenant_id)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def create(session: AsyncSession, name: str, domain: Optional[str] = None, website_url: Optional[str] = None) -> Tenant:
        tenant = Tenant(name=name, domain=domain, website_url=website_url)
        session.add(tenant)
        await session.commit()
        await session.refresh(tenant)
        return tenant

