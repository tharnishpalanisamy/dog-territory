import asyncio

from app.core import settings
from google import genai
from google.genai import types


class GeminiProvider:
    def __init__(self):
        self.client = genai.Client(api_key=settings.gemini_api_key.get_secret_value())
        self.async_client = self.client.aio
        self.model = settings.gemini_model

    async def generate_response(self, prompt: str) -> str:
        try:
            async with asyncio.timeout(settings.gemini_timeout):
                response = await self.async_client.models.generate_content(
                    model=self.model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.7, max_output_tokens=1024
                    ),
                )

            if not response.text:
                raise RuntimeError("Gemini returned an empty response")
            return response.text

        except TimeoutError:
            raise RuntimeError("Gemini request timed out")

    async def close(self):
        await self.async_client.aclose()
