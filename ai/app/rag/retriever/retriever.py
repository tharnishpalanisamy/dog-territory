from app.providers.protocols import EmbeddingProvider
from app.rag.hybrid_search import reciprocal_rank_fusion
from app.rag.models import KnowledgeChunk
from app.repository.protocol import KnowledgeChunkRepositoryProtocol


class KnowledgeRetriever:
    MAX_COSINE_DISTANCE = 0.30

    def __init__(
        self,
        embedding_provider: EmbeddingProvider,
        repository: KnowledgeChunkRepositoryProtocol,
        strategy: str = "vector",
    ):
        if strategy not in {"vector", "hybrid"}:
            raise ValueError("Unsupported retrieval strategy")

        self.embedding_provider = embedding_provider
        self.repository = repository
        self.strategy = strategy

    async def retrieve(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[tuple[KnowledgeChunk, float]]:

        if not query.strip():
            raise ValueError("Query cannot be empty")

        if top_k <= 0:
            raise ValueError("top_k must be positive")

        query_embedding = await self.embedding_provider.embed_query(query)

        vector_results = await self.repository.search_similar(
            query_embedding=query_embedding,
            limit=top_k,
        )

        relevant_vector_results = [
            (chunk, distance)
            for chunk, distance in vector_results
            if distance <= self.MAX_COSINE_DISTANCE
        ]

        if self.strategy == "vector":
            return [
                (chunk, distance)
                for chunk, distance in relevant_vector_results
                if distance <= self.MAX_COSINE_DISTANCE
            ]

        text_results = await self.repository.search_text(
            query=query,
            limit=top_k,
        )

        return reciprocal_rank_fusion(
            vector_results=vector_results,
            text_results=text_results,
            limit=top_k,
        )
