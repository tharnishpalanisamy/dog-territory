from typing import Annotated

import httpx
from fastapi import Depends, Request

from app.clients import AIServiceClient
from app.dependencies.conversation_repository_dependency import (
    get_conversation_repository,
    get_message_repository,
)
from app.repositories.implementation import ConversationRepository, MessageRepository
from app.services.implementation import ChatService


def get_http_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.ai_client


def get_ai_client(
    client: Annotated[httpx.AsyncClient, Depends(get_http_client)],
) -> AIServiceClient:
    return AIServiceClient(client)


def get_chat_service(
    ai_client: Annotated[AIServiceClient, Depends(get_ai_client)],
    message_repository: Annotated[MessageRepository, Depends(get_message_repository)],
    conversation_repository: Annotated[
        ConversationRepository, Depends(get_conversation_repository)
    ],
) -> ChatService:
    return ChatService(ai_client, message_repository, conversation_repository)
