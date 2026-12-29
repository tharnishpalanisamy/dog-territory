from uuid import UUID as PyUUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Message


class MessageRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, message: Message):
        self.db.add(message)
        await self.db.flush()
        await self.db.refresh(message)
        return message

    async def get_by_conversation_id(self, conversation_id: PyUUID, filters):
        query = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .limit(filters["limit"])
            .offset(filters["skip"]) 
        )

        if filters["order"] == "asc":
            query = query.order_by(Message.created_at.asc())
        else:
            query = query.order_by(Message.created_at.desc())

        result = await self.db.scalars(query)
        return result.all()

    async def delete_by_id(self, conversation_id: PyUUID, message_id: PyUUID) -> bool:
        result = await self.db.execute(
            delete(Message).where(
                Message.id == message_id,
                Message.conversation_id == conversation_id,
            )
        )
        return result.rowcount > 0
