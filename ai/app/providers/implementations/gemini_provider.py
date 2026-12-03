import asyncio
import logging

from app.core.config import settings
from app.core.exceptions import (
    AIProviderRequestError,
    AIProviderTimeoutError,
    AIProviderUnavailableError,
    AIRateLimitError,
)
from google import genai
from google.genai import types
from google.genai.errors import APIError

logger = logging.getLogger(__name__)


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
                        temperature=0.7,
                        max_output_tokens=1024,
                    ),
                )

            if not response.text:
                raise AIProviderRequestError("Gemini returned an empty response")

            return response.text

        except TimeoutError as exc:
            raise AIProviderTimeoutError("AI provider request timed out") from exc

        except APIError as exc:
            logger.exception(
                "Gemini API error | Status: %s | Message: %s",
                exc.code,
                exc.message,
            )

            if exc.code == 429:
                raise AIRateLimitError("AI provider rate limit exceeded") from exc

            if exc.code in (500, 502, 503):
                raise AIProviderUnavailableError(
                    "AI provider is temporarily unavailable"
                ) from exc

            if exc.code == 504:
                raise AIProviderTimeoutError("AI provider request timed out") from exc

            raise AIProviderRequestError("AI provider request failed") from exc

    async def close(self):
        await self.async_client.aclose()
