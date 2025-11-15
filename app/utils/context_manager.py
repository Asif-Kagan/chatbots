from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User, Conversation
from app.services.tenant_service import TenantService
from app.services.user_service import UserService
from app.services.conversation_service import ConversationService
from app.services.tenant_service import TenantService


class RequestContext:
    def __init__(
        self,
        session: AsyncSession,
        tenant_id: int,
        user_id: int,
        conversation_id: Optional[int] = None,
        thread_id: Optional[str] = None,
    ):
        self.session = session
        self.tenant_id = tenant_id
        self.user_id = user_id
        self.conversation_id = conversation_id
        self.thread_id = thread_id

    @classmethod
    async def create_from_phone(
        cls,
        session: AsyncSession,
        phone_number: str,
    ) -> "RequestContext":
        tenant = await TenantService.get_by_phone_number(session, phone_number)
        if not tenant:
            raise ValueError(f"No tenant found for phone number: {phone_number}")
        
        user = await UserService.get_or_create(session, tenant.id, phone_number)
        conversation = await ConversationService.get_or_create(session, user.id)
        
        return cls(
            session=session,
            tenant_id=tenant.id,
            user_id=user.id,
            conversation_id=conversation.id,
            thread_id=conversation.thread_id,
        )

