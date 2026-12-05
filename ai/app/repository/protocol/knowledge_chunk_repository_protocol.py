from typing import Protocol
from uuid import UUID

from app.rag import Document
from app.rag.models import KnowledgeChunk


class KnowledgeChunkRepositoryProtocol(Protocol):
    async def replace_many_documents(
        self,
        documents: list[tuple[UUID, list[Document], list[list[float]]]],
        embedding_model: str,
    ) -> None: ...

    async def get_by_document_id(
        self,
        document_id: UUID,
    ) -> list[KnowledgeChunk]: ...
