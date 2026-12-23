from typing import Annotated

from app.core.config import settings
from app.dependencies import get_chat_service
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.implementation import ChatService
from fastapi import APIRouter, Depends, Request
 
router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


@router.post("/", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    request: Request,
    service: Annotated[ChatService, Depends(get_chat_service)],
):
    response = await service.chat(payload.message)

    return ChatResponse(
        response=response["response"],
        model=settings.gemini_model,
        sources=response["sources"],
    )
