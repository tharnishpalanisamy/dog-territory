from typing import Annotated
from uuid import UUID

from app.dependencies import get_conversation_service, get_current_user
from app.models import User
from app.schemas import (
    ConversationCreate,
    ConversationCreateResponse,
    ConversationFilters,
    ConversationMessageResponse,
    ConversationSendResponse,
    ConversationUpdate,
    MessageCreate,
    MessageFilters,
)
from app.services.implementation import ConversationService
from fastapi import APIRouter, Depends, Response, status

router = APIRouter(prefix="/conversations", tags=["Conversations"])


@router.post(
    "/", response_model=ConversationCreateResponse, status_code=status.HTTP_201_CREATED
)
async def create_conversation(
    payload: ConversationCreate,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[ConversationService, Depends(get_conversation_service)],
):
    return await service.create_conversation(payload, user)


@router.get("/")
async def get_conversations(
    user: Annotated[User, Depends(get_current_user)], 
    service: Annotated[ConversationService, Depends(get_conversation_service)],
    filters: Annotated[ConversationFilters, Depends()],
):
    return await service.get_all_conversations(filters, user)


@router.get("/{conversation_id}")
async def get_conversation(
    conversation_id: UUID,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[ConversationService, Depends(get_conversation_service)],
):
    return await service.get_conversation_by_id(conversation_id, user)


@router.patch("/{conversation_id}")
async def update_conversation(
    conversation_id: UUID,
    payload: ConversationUpdate,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[ConversationService, Depends(get_conversation_service)],
):
    return await service.update_conversation_by_id(conversation_id, payload, user)


@router.delete("/{conversation_id}")
async def delete_conversation(
    conversation_id: UUID,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[ConversationService, Depends(get_conversation_service)],
):
    return await service.delete_conversation_by_id(conversation_id, user)


@router.post("/{conversation_id}/chat", response_model=ConversationSendResponse)
async def chat(
    conversation_id: UUID,
    payload: MessageCreate,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[ConversationService, Depends(get_conversation_service)],
):
    return await service.create_message(conversation_id, payload, user)


@router.get(
    "/{conversation_id}/messages",
    response_model=list[ConversationMessageResponse],
)
async def get_conversation_messages(
    conversation_id: UUID,
    user: Annotated[User, Depends(get_current_user)],
    filters: Annotated[MessageFilters, Depends()],
    service: Annotated[ConversationService, Depends(get_conversation_service)],
):
    return await service.get_messages_by_conversation_id(conversation_id, user, filters)


@router.delete("/{conversation_id}/messages/{message_id}")
async def delete_conversation_message(
    conversation_id: UUID,
    message_id: UUID,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[ConversationService, Depends(get_conversation_service)],
):
    await service.delete_message(conversation_id, message_id, user)
    return Response(status_code=204)
