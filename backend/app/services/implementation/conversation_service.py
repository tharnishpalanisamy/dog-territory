from uuid import UUID as PyUUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import ConversationNotFound
from app.models import Conversation, User
from app.repositories.implementation import ConversationRepository
from app.schemas import ConversationCreate, ConversationFilters, ConversationUpdate


class ConversationService:
    def __init__(self, db: AsyncSession, repository: ConversationRepository):
        self.db = db
        self.repository = repository

    async def create_conversation(self, payload: ConversationCreate, user: User):
        try:
            conversation = Conversation(user_id=user.id, title=payload.title)
            result = await self.repository.create(conversation)
            await self.db.commit()
            return result
        except Exception:
            await self.db.rollback()
            raise

    async def get_all_conversations(self, filters: ConversationFilters, user: User):
        result = await self.repository.get_all(
            user_id=user.id, limit=filters.limit, skip=filters.skip
        )
        return result

    async def get_conversation_by_id(self, conversation_id: PyUUID):
        result = await self.repository.get_by_id(conversation_id)
        return result

    async def update_conversation_by_id(
        self, conversation_id: PyUUID, payload: ConversationUpdate
    ):
        conversation = self.repository.get_by_id(conversation_id)
        if conversation is None:
            raise ConversationNotFound("Conversation not found!")

        try:
            result = await self.repository.update(conversation, payload.title)
            await self.db.commit()
            return result
        except Exception:
            await self.db.rollback()
            raise

    async def delete_conversation_by_id(self, conversation_id: PyUUID):
        try:
            result = await self.repository.delete_by_id(conversation_id)
            await self.db.commit()

            return result
        except Exception:
            await self.db.rollback()
            raise
