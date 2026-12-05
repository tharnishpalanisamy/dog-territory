from app.providers.implementations import GeminiEmbeddingProvider
from app.rag.chunker import RecursiveCharacterChunker
from app.rag.ingestion.service import KnowledgeIngestionService
from app.rag.loader import MarkDownDocumentLoader
from app.rag.retriever import KnowledgeRetriever
from app.repository.implementation import (
    KnowledgeChunkRepository,
)
from sqlalchemy.ext.asyncio import AsyncSession


def get_knowledge_ingestion_service(
    db: AsyncSession,
) -> KnowledgeIngestionService:

    return KnowledgeIngestionService(
        loader=MarkDownDocumentLoader(),
        chunker=RecursiveCharacterChunker(),
        embedding_provider=GeminiEmbeddingProvider(),
        repository=KnowledgeChunkRepository(db),
    )


def get_knowledge_retriever(db: AsyncSession):
    return KnowledgeRetriever(
        embedding_provider=GeminiEmbeddingProvider(),
        repository=KnowledgeChunkRepository(db),
    )
