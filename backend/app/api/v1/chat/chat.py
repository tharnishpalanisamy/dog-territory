from typing import Annotated

from app.dependencies import get_chat_service, get_current_user
from app.models import User
from app.schemas import ChatRequest, ChatResponse
from app.services.implementation import ChatService
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    user: Annotated[User, Depends(get_current_user)],
    service: Annotated[ChatService, Depends(get_chat_service)],
):
    return await service.chat(payload)
