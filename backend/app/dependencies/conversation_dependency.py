from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_db
from app.repositories.implementation import ConversationRepository
from app.services.implementation import ConversationService


def get_conversation_repository(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ConversationRepository:
    return ConversationRepository(db)


def get_conversation_service(
    db: Annotated[AsyncSession, Depends(get_db)],
    repository: Annotated[ConversationRepository, Depends(get_conversation_repository)],
) -> ConversationService:
    ConversationService(db, repository)
