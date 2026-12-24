from app.clients import AIServiceClient
from app.schemas import ChatRequest


class ChatService:
    def __init__(self, ai_client: AIServiceClient):
        self.ai_client = ai_client

    async def chat(self, chat_request: ChatRequest):
        response = await self.ai_client.chat(chat_request.message)
        return response
