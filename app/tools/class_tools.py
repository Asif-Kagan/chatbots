from typing import Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models import Class, ClassRegistration, User
from app.core.database import AsyncSessionLocal


async def get_class_schedule(class_name: Optional[str] = None, tenant_id: Optional[int] = None, user_id: Optional[int] = None) -> str:
    async with AsyncSessionLocal() as session:
        if class_name:
            result = await session.execute(
                select(Class).where(
                    Class.name.ilike(f"%{class_name}%"),
                    Class.tenant_id == tenant_id,
                    Class.is_active == True,
                )
            )
            classes = result.scalars().all()
        else:
            result = await session.execute(
                select(Class).where(
                    Class.tenant_id == tenant_id,
                    Class.is_active == True,
                )
            )
            classes = result.scalars().all()
        
        if not classes:
            return "No classes found."
        
        schedule_text = "Class Schedule:\n\n"
        for class_item in classes:
            schedule_text += f"{class_item.name}:\n"
            schedule_text += f"  Description: {class_item.description or 'N/A'}\n"
            schedule_text += f"  Schedule: {class_item.schedule}\n"
            schedule_text += f"  Capacity: {class_item.capacity}\n"
            schedule_text += f"  Current Enrollment: {class_item.current_enrollment}\n\n"
        
        return schedule_text


async def get_class_availability(class_name: str, tenant_id: Optional[int] = None, user_id: Optional[int] = None) -> str:
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Class).where(
                Class.name.ilike(f"%{class_name}%"),
                Class.tenant_id == tenant_id,
                Class.is_active == True,
            )
        )
        class_item = result.scalar_one_or_none()
        
        if not class_item:
            return f"Class '{class_name}' not found."
        
        available_spots = class_item.capacity - class_item.current_enrollment
        status = "Available" if available_spots > 0 else "Full"
        
        return f"Class: {class_item.name}\nStatus: {status}\nAvailable Spots: {available_spots}\nCapacity: {class_item.capacity}\nCurrent Enrollment: {class_item.current_enrollment}"


async def register_to_class(class_name: str, tenant_id: Optional[int] = None, user_id: Optional[int] = None) -> str:
    if not user_id:
        return "User ID is required for registration."
    
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(Class).where(
                Class.name.ilike(f"%{class_name}%"),
                Class.tenant_id == tenant_id,
                Class.is_active == True,
            )
        )
        class_item = result.scalar_one_or_none()
        
        if not class_item:
            return f"Class '{class_name}' not found."
        
        available_spots = class_item.capacity - class_item.current_enrollment
        if available_spots <= 0:
            return f"Sorry, '{class_item.name}' is full. No available spots."
        
        existing_registration = await session.execute(
            select(ClassRegistration).where(
                ClassRegistration.class_id == class_item.id,
                ClassRegistration.user_id == user_id,
            )
        )
        if existing_registration.scalar_one_or_none():
            return f"You are already registered for '{class_item.name}'."
        
        registration = ClassRegistration(
            class_id=class_item.id,
            user_id=user_id,
            status="registered",
        )
        class_item.current_enrollment += 1
        
        session.add(registration)
        await session.commit()
        
        return f"Successfully registered for '{class_item.name}'!"

