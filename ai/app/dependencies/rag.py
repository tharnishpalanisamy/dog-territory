from typing import Annotated

from app.database import get_db
from app.providers.implementations import GeminiEmbeddingProvider
from app.rag.chunker import RecursiveCharacterChunker
from app.rag.context import ContextBuilder
from app.rag.ingestion.service import KnowledgeIngestionService
from app.rag.loader import MarkDownDocumentLoader
from app.rag.prompts import RagPromptBuilder
from app.rag.retriever import KnowledgeRetriever
from app.repository.implementation import (
    KnowledgeChunkRepository,
)
from app.services.implementation import ChatService
from fastapi import Depends, Request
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


def get_chat_service(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ChatService:

    retriever = KnowledgeRetriever(
        embedding_provider=request.app.state.embedding_provider,
        repository=KnowledgeChunkRepository(db),
        strategy="hybrid",
    )

    return ChatService(
        llm_provider=request.app.state.gemini_provider,
        retriever=retriever,
        context_builder=ContextBuilder(),
        prompt_builder=RagPromptBuilder(),
    )
