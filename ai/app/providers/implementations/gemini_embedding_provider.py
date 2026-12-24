import asyncio
import re
import time

from app.core import settings
from google import genai
from google.genai import errors, types


class GeminiEmbeddingProvider:
    def __init__(
        self,
        max_retries: int = 5,
        base_delay: float = 2.0,
        max_delay: float = 60.0,
        min_request_interval: float = 0.7,
    ):
        self.client = genai.Client(api_key=settings.gemini_api_key.get_secret_value())
        self.async_client = self.client.aio

        self.model = settings.embedding_model
        self.dimensions = settings.embedding_dimensions

        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.min_request_interval = min_request_interval

        self._request_lock = asyncio.Lock()
        self._last_request_at = 0.0

    def _get_retry_delay(
        self,
        error: Exception,
        attempt: int,
    ) -> float:

        error_message = str(error)

        # Respect Google's suggested retry duration.
        patterns = [
            r"Please retry in\s+(\d+(?:\.\d+)?)s",
            r'"retryDelay":\s*"(\d+(?:\.\d+)?)s"',
        ]

        for pattern in patterns:
            match = re.search(pattern, error_message, re.IGNORECASE)

            if match:
                return min(float(match.group(1)) + 1, self.max_delay)

        # Exponential backoff when no retry duration is provided.
        return min(
            self.base_delay * (2**attempt),
            self.max_delay,
        )

    async def _embed(
        self,
        contents: str | list[str],
        task_type: str,
    ) -> list[list[float]]:

        config = types.EmbedContentConfig(
            task_type=task_type,
            output_dimensionality=self.dimensions,
        )

        for attempt in range(self.max_retries + 1):
            try:
                # Serialize requests and maintain a minimum interval.
                async with self._request_lock:
                    elapsed = time.monotonic() - self._last_request_at

                    remaining = self.min_request_interval - elapsed

                    if remaining > 0:
                        await asyncio.sleep(remaining)

                    self._last_request_at = time.monotonic()

                    response = await self.async_client.models.embed_content(
                        model=self.model,
                        contents=contents,
                        config=config,
                    )

                if not response.embeddings:
                    raise ValueError("Embedding provider returned no embeddings")

                vectors = [embedding.values for embedding in response.embeddings]

                if any(vector is None for vector in vectors):
                    raise ValueError("Embedding provider returned an empty embedding")

                result = [vector for vector in vectors if vector is not None]

                if any(len(vector) != self.dimensions for vector in result):
                    raise ValueError("Unexpected embedding dimensions")

                return result

            except errors.APIError as exc:
                retryable = exc.code in (429, 500, 502, 503, 504)

                if not retryable or attempt >= self.max_retries:
                    raise

                delay = self._get_retry_delay(exc, attempt)

                await asyncio.sleep(delay)

        raise RuntimeError("Embedding request failed after retries")

    async def embed_documents(
        self,
        texts: list[str],
    ) -> list[list[float]]:

        if not texts:
            return []

        return await self._embed(
            contents=texts,
            task_type="RETRIEVAL_DOCUMENT",
        )

    async def embed_query(
        self,
        text: str,
    ) -> list[float]:

        if not text.strip():
            raise ValueError("Query cannot be empty")

        embeddings = await self._embed(
            contents=text,
            task_type="RETRIEVAL_QUERY",
        )

        if len(embeddings) != 1:
            raise ValueError("Expected exactly one query embedding")

        return embeddings[0]

    async def close(self):
        await self.async_client.aclose()
