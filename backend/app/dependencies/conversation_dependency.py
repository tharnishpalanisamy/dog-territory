from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.dependencies.chat_dependency import get_chat_service
from app.repositories.implementation import ConversationRepository, MessageRepository
from app.services.implementation import ChatService, ConversationService


def get_conversation_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ConversationRepository:
    return ConversationRepository(db)


def get_message_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> MessageRepository:
    return MessageRepository(db)


def get_conversation_service(
    db: Annotated[AsyncSession, Depends(get_db)],
    repository: Annotated[ConversationRepository, Depends(get_conversation_repository)],
    message_repository: Annotated[MessageRepository, Depends(get_message_repository)],
    chat_service: Annotated[ChatService, Depends(get_chat_service)],
) -> ConversationService:
    return ConversationService(db, repository, message_repository, chat_service)
