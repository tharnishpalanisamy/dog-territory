from uuid import UUID as PyUUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Conversation


class ConversationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, conversation: Conversation) -> Conversation:
        self.db.add(conversation)
        await self.db.flush()
        await self.db.refresh(conversation)
        return conversation

    async def get_all(self, user_id, limit, skip):
        query = (
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
            .limit(limit)
            .offset(skip)
        )

        result = await self.db.scalars(query)
        return result.all()

    async def get_by_id(self, id):
        query = select(Conversation).where(Conversation.id == id)
        result = await self.db.scalar(query)
        return result

    async def update(self, Conversation: Conversation, title: str):
        Conversation.title = title
        await self.db.flush()
        await self.db.refresh(Conversation)
        return Conversation

    async def delete_by_id(self, id: PyUUID) -> bool:
        result = await self.db.execute(
            delete(Conversation).where(Conversation.id == id)
        )
        return result.rowcount > 0
