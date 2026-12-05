from uuid import UUID

from app.rag import Document
from app.rag.models import KnowledgeChunk
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession


class KnowledgeChunkRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def replace_many_documents(
        self,
        documents: list[tuple[UUID, list[Document], list[list[float]]]],
        embedding_model: str,
    ) -> None:

        if not documents:
            return

        document_ids = [item[0] for item in documents]

        records = []

        # Validate and prepare everything before deleting old records.
        for document_id, chunks, embeddings in documents:
            if len(chunks) != len(embeddings):
                raise ValueError("Chunk count and embedding count do not match")

            for chunk, embedding in zip(chunks, embeddings):
                if len(embedding) != 768:
                    raise ValueError("Embedding must contain exactly 768 dimensions")

                records.append(
                    KnowledgeChunk(
                        document_id=document_id,
                        chunk_index=chunk.metadata["chunk_index"],
                        content=chunk.content,
                        chunk_metadata=chunk.metadata,
                        embedding=embedding,
                        embedding_model=embedding_model,
                    )
                )

        # One DELETE statement for all documents.
        await self.db.execute(
            delete(KnowledgeChunk).where(KnowledgeChunk.document_id.in_(document_ids))
        )

        # Add all new records together.
        if records:
            self.db.add_all(records)

        # Send pending changes to PostgreSQL.
        await self.db.flush()

    async def get_by_document_id(
        self,
        document_id: UUID,
    ) -> list[KnowledgeChunk]:

        result = await self.db.execute(
            select(KnowledgeChunk)
            .where(KnowledgeChunk.document_id == document_id)
            .order_by(KnowledgeChunk.chunk_index)
        )

        return list(result.scalars().all())
