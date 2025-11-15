from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models import Conversation


class ConversationService:
    @staticmethod
    async def get_or_create(session: AsyncSession, user_id: int, thread_id: Optional[str] = None) -> Conversation:
        if thread_id:
            result = await session.execute(
                select(Conversation).where(Conversation.thread_id == thread_id)
            )
            conversation = result.scalar_one_or_none()
            if conversation:
                return conversation
        
        conversation = Conversation(user_id=user_id, thread_id=thread_id)
        session.add(conversation)
        await session.commit()
        await session.refresh(conversation)
        return conversation

    @staticmethod
    async def update_thread_id(session: AsyncSession, conversation_id: int, thread_id: str) -> None:
        result = await session.execute(
            select(Conversation).where(Conversation.id == conversation_id)
        )
        conversation = result.scalar_one()
        conversation.thread_id = thread_id
        await session.commit()

