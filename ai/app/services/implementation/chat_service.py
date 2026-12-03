from app.providers.implementations import GeminiProvider


class ChatService:
    def __init__(self, gemini_provider: GeminiProvider):
        self.gemini_provider = gemini_provider

    async def chat(self, message: str) -> str:
        return await self.gemini_provider.generate_response(message)
