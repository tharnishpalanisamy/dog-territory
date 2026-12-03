from app.core.config import settings
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.implementation import ChatService
from fastapi import APIRouter, Request

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


@router.post("/", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    request: Request,
):
    service: ChatService = request.app.state.chat_service

    response = await service.chat(payload.message)

    return ChatResponse(
        response=response,
        model=settings.gemini_model,
    )
