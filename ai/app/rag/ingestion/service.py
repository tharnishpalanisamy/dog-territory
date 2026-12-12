from dataclasses import dataclass
from pathlib import Path
from uuid import NAMESPACE_URL, UUID, uuid5

from app.providers.protocols import EmbeddingProvider
from app.rag.chunker import RecursiveCharacterChunker
from app.rag.document import Document
from app.rag.loader import MarkDownDocumentLoader
from app.repository.implementation import (
    KnowledgeChunkRepository,
)


@dataclass
class PreparedKnowledgeDocument:
    document_id: UUID
    chunks: list[Document]
    embeddings: list[list[float]]


class KnowledgeIngestionService:
    def __init__(
        self,
        loader: MarkDownDocumentLoader,
        chunker: RecursiveCharacterChunker,
        embedding_provider: EmbeddingProvider,
        repository: KnowledgeChunkRepository,
    ):
        self.loader = loader
        self.chunker = chunker
        self.embedding_provider = embedding_provider
        self.repository = repository

    async def prepare_directory(
        self,
        directory: Path,
    ) -> list[PreparedKnowledgeDocument]:

        documents = self.loader.load_directory(directory)

        prepared_documents = []

        for document in documents:
            document_id = uuid5(
                NAMESPACE_URL,
                f"dog-territory:{document.metadata['document_id']}",
            )

            chunks = self.chunker.split_document(document)

            if not chunks:
                continue

            texts = [chunk.content for chunk in chunks]

            embeddings = await self.embedding_provider.embed_documents(texts)

            if len(embeddings) != len(chunks):
                raise ValueError(
                    f"Embedding count mismatch for document {document.metadata['document_id']}"
                )

            prepared_documents.append(
                PreparedKnowledgeDocument(
                    document_id=document_id,
                    chunks=chunks,
                    embeddings=embeddings,
                )
            )

        return prepared_documents

    async def persist_documents(
        self,
        prepared_documents: list[PreparedKnowledgeDocument],
    ) -> dict:

        if not prepared_documents:
            return {
                "documents_processed": 0,
                "chunks_created": 0,
            }

        documents = [
            (
                prepared.document_id,
                prepared.chunks,
                prepared.embeddings,
            )
            for prepared in prepared_documents
        ]

        await self.repository.replace_many_documents(
            documents=documents,
            embedding_model=self.embedding_provider.model,
        )

        return {
            "documents_processed": len(prepared_documents),
            "chunks_created": sum(
                len(prepared.chunks) for prepared in prepared_documents
            ),
        }
