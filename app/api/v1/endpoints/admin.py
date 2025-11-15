from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.schemas import (
    TenantCreate,
    TenantResponse,
    TenantConfigurationResponse,
    ClassCreate,
    ClassResponse,
    ClassRegistrationResponse,
)
from app.services.tenant_service import TenantService
from app.db.models import Class, ClassRegistration
from sqlalchemy import select

router = APIRouter()


@router.post("/tenants", response_model=TenantResponse)
async def create_tenant(
    tenant_data: TenantCreate,
    db: AsyncSession = Depends(get_db),
):
    tenant = await TenantService.create(
        db,
        tenant_data.name,
        tenant_data.domain,
        tenant_data.website_url,
    )
    return TenantResponse.model_validate(tenant)


@router.get("/tenants/{tenant_id}", response_model=TenantResponse)
async def get_tenant(
    tenant_id: int,
    db: AsyncSession = Depends(get_db),
):
    tenant = await TenantService.get_by_id(db, tenant_id)
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    return TenantResponse.model_validate(tenant)


@router.get("/tenants/{tenant_id}/configuration", response_model=TenantConfigurationResponse)
async def get_tenant_configuration(
    tenant_id: int,
    db: AsyncSession = Depends(get_db),
):
    config = await TenantService.get_configuration(db, tenant_id)
    if not config:
        raise HTTPException(status_code=404, detail="Configuration not found")
    return TenantConfigurationResponse.model_validate(config)


@router.post("/tenants/{tenant_id}/classes", response_model=ClassResponse)
async def create_class(
    tenant_id: int,
    class_data: ClassCreate,
    db: AsyncSession = Depends(get_db),
):
    tenant = await TenantService.get_by_id(db, tenant_id)
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    
    class_item = Class(
        tenant_id=tenant_id,
        name=class_data.name,
        description=class_data.description,
        schedule=class_data.schedule,
        capacity=class_data.capacity,
        is_active=class_data.is_active,
    )
    db.add(class_item)
    await db.commit()
    await db.refresh(class_item)
    return ClassResponse.model_validate(class_item)


@router.get("/tenants/{tenant_id}/classes", response_model=List[ClassResponse])
async def list_classes(
    tenant_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Class).where(Class.tenant_id == tenant_id)
    )
    classes = result.scalars().all()
    return [ClassResponse.model_validate(c) for c in classes]


@router.get("/tenants/{tenant_id}/registrations", response_model=List[ClassRegistrationResponse])
async def list_registrations(
    tenant_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ClassRegistration)
        .join(Class)
        .where(Class.tenant_id == tenant_id)
    )
    registrations = result.scalars().all()
    return [ClassRegistrationResponse.model_validate(r) for r in registrations]

