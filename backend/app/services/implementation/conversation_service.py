from datetime import UTC, datetime
from uuid import UUID as PyUUID

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import setting
from app.exceptions import ConversationNotFound, NotAuthorizedException
from app.models import Conversation, Message, User
from app.repositories.implementation import ConversationRepository, MessageRepository
from app.schemas import (
    ChatRequest,
    ConversationCreate,
    ConversationFilters,
    ConversationUpdate,
    MessageCreate,
    MessageFilters,
)
from app.services.implementation import ChatService
from app.utilities.conversation import generate_conversation_title


class ConversationService:
    def __init__(
        self,
        db: AsyncSession,
        repository: ConversationRepository,
        message_repository: MessageRepository,
        chat_service: ChatService,
    ):
        self.db = db
        self.repository = repository
        self.message_repository = message_repository
        self.chat_service = chat_service

    async def create_conversation(self, payload: ConversationCreate, user: User):
        try:
            # The frontend sends the first user message as `title` when there
            # is no active conversation. Derive and persist the title here so
            # title formatting has one authoritative implementation.
            title = generate_conversation_title(payload.title)
            conversation = Conversation(user_id=user.id, title=title)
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

    async def get_conversation_by_id(self, conversation_id: PyUUID, user: User):
        result = await self.repository.get_by_id(conversation_id)
        if result is None:
            raise ConversationNotFound("Conversation not found!")
        if result.user_id != user.id:
            raise NotAuthorizedException(
                "User is not authorized to access this conversation"
            )
        return result

    async def update_conversation_by_id(
        self, conversation_id: PyUUID, payload: ConversationUpdate, user: User
    ):
        conversation = await self.repository.get_by_id(conversation_id)
        if conversation is None:
            raise ConversationNotFound("Conversation not found!")
        if conversation.user_id != user.id:
            raise NotAuthorizedException(
                "User is not authorized to access this conversation"
            )

        try:
            result = await self.repository.update(conversation, payload.title)
            await self.db.commit()
            return result
        except Exception:
            await self.db.rollback()
            raise

    async def delete_conversation_by_id(self, conversation_id: PyUUID, user: User):
        conversation = await self.repository.get_by_id(conversation_id)
        if conversation is None:
            raise ConversationNotFound("Conversation not found!")
        if conversation.user_id != user.id:
            raise NotAuthorizedException(
                "User is not authorized to access this conversation"
            )
        try:
            result = await self.repository.delete_by_id(conversation_id)
            await self.db.commit()

            return result
        except Exception:
            await self.db.rollback()
            raise

    async def get_messages_by_conversation_id(
        self, conversation_id: PyUUID, user: User, filters: MessageFilters
    ):
        conversation = await self.repository.get_by_id(conversation_id)

        if conversation is None:
            raise ConversationNotFound("Conversation not found!")
        if conversation.user_id != user.id:
            raise NotAuthorizedException(
                "User is not authorized to access this conversation"
            )
        result = await self.message_repository.get_by_conversation_id(
            conversation_id, filters.model_dump()
        )

        return result

    async def delete_message(
        self, conversation_id: PyUUID, message_id: PyUUID, user: User
    ) -> None:
        conversation = await self.repository.get_by_id(conversation_id)
        if conversation is None:
            raise ConversationNotFound("Conversation not found!")
        if conversation.user_id != user.id:
            raise NotAuthorizedException(
                "User is not authorized to access this conversation"
            )

        try:
            deleted = await self.message_repository.delete_by_id(
                conversation_id, message_id
            )
            if not deleted:
                raise HTTPException(status_code=404, detail="Message not found")
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise

    async def create_message(
        self,
        conversation_id: PyUUID,
        payload: MessageCreate,
        user: User,
    ):
        conversation = await self.repository.get_by_id(conversation_id)

        if conversation is None or conversation.user_id != user.id:
            raise ConversationNotFound("Conversation not found!")

        # ChatService fetches this conversation's saved history and attaches it
        # to the request before calling the AI. The pending question is included
        # in the request but is not saved until an AI response succeeds.
        chat_request = ChatRequest(
            message=payload.content,
        )

        # Generate the response before persisting either message. If this
        # call fails, the conversation remains unchanged in the database.
        chat_response = await self.chat_service.chat(chat_request, conversation_id)

        # Persist the exchange together after the AI responds successfully.
        user_message = Message(
            conversation_id=conversation_id,
            role="user",
            content=payload.content,
            sources=[],
        )
        ai_message = Message(
            conversation_id=conversation_id,
            role="assistant",
            content=chat_response['response'],
            sources=chat_response.get("sources", []),
        )

        try:
            await self.message_repository.create(user_message)
            await self.message_repository.create(ai_message)
            conversation.updated_at = datetime.now(UTC)
            await self.db.commit()
        except Exception:
            await self.db.rollback()
            raise

        return {
            "conversation_id": conversation_id,
            "user_message": user_message,
            "assistant_message": ai_message,
        }
