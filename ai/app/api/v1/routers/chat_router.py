from typing import Annotated

from app.core.config import settings
from app.dependencies import get_chat_service, verify_internal_service
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.implementation import ChatService
from fastapi import APIRouter, Depends

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


@router.post("/", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    _: Annotated[None, Depends(verify_internal_service)],
    service: Annotated[ChatService, Depends(get_chat_service)],
):
    response = await service.chat(payload.message, payload.history)

    return ChatResponse(
        response=response["response"],
        model=response.get("model", settings.gemini_model),
        sources=response["sources"],
    )
