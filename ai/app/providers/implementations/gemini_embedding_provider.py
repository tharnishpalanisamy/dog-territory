from app.core import settings
from google import genai
from google.genai import types


class GeminiEmbeddingProvider:
    def __init__(self):
        self.client = genai.Client(api_key=settings.gemini_api_key.get_secret_value())
        self.async_client = self.client.aio
        self.model = settings.embedding_model
        self.dimensions = settings.embedding_dimensions

    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        response = await self.async_client.models.embed_content(
            model=self.model,
            contents=texts,
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_DOCUMENT",
                output_dimensionality=self.dimensions,
            ),
        )
        if not response.embeddings:
            raise ValueError("Embedding provider returned no embeddings")

        if len(response.embeddings) != len(texts):
            raise ValueError("Embedding count does not match input count")

        vectors = [embedding.values for embedding in response.embeddings]

        if any(vector is None for vector in vectors):
            raise ValueError("Embedding provider returned an empty embedding")

        vectors = [vector for vector in vectors if vector is not None]

        if any(len(vector) != self.dimensions for vector in vectors):
            raise ValueError("Unexpected embedding dimensions")

        return vectors

    async def embed_query(self, text: str) -> list[float]:
        if not text.strip():
            raise ValueError("Query Cannot be empty ")

        response = await self.async_client.models.embed_content(
            model=self.model,
            contents=text,
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_QUERY", output_dimensionality=self.dimensions
            ),
        )

        if not response.embeddings:
            raise ValueError("Embedding provider returned no embedding")

        vector = response.embeddings[0].values
        if vector is None:
            raise ValueError("Embedding provider returned an empty embedding")

        if len(vector) != self.dimensions:
            raise ValueError("Unexpected embedding dimensions")

        return vector

    async def close(self):
        await self.async_client.aclose()
