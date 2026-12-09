from app.providers.protocols import EmbeddingProvider
from app.rag.models import KnowledgeChunk
from app.repository.implementation import KnowledgeChunkRepository


class KnowledgeRetriever:
    MAX_COSINE_DISTANCE = 0.30

    def __init__(
        self,
        embedding_provider: EmbeddingProvider,
        repository: KnowledgeChunkRepository,
    ):
        self.embedding_provider = embedding_provider
        self.repository = repository

    async def retrieve(
        self, query: str, top_k: int = 5
    ) -> list[tuple[KnowledgeChunk, float]]:
        if not query.strip():
            raise ValueError("Query cannot be empty")

        if top_k <= 0:
            raise ValueError("top_k must be positive")

        query_embedding = await self.embedding_provider.embed_query(query)

        result = await self.repository.search_similar(
            query_embedding=query_embedding, limit=top_k
        )
        relevant_result = [
            (chunk, distance)
            for chunk, distance in result
            if distance <= self.MAX_COSINE_DISTANCE
        ]
        return relevant_result
