from uuid import UUID

from app.core import settings
from app.rag import Document
from app.rag.models import KnowledgeChunk
from sqlalchemy import delete, func, select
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
                if len(embedding) != settings.embedding_dimensions:
                    raise ValueError(
                        f"Embedding must contain exactly {settings.embedding_dimensions} dimensions"
                    )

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

    async def search_similar(
        self,
        query_embedding: list[float],
        limit: int = 5,
    ) -> list[tuple[KnowledgeChunk, float]]:
        if len(query_embedding) != settings.embedding_dimensions:
            raise ValueError(
                f"Query embedding must have {settings.embedding_dimensions} dimensions"
            )

        if limit <= 0:
            raise ValueError("Limit must be positive")

        distance = KnowledgeChunk.embedding.cosine_distance(query_embedding)
        statement = (
            select(
                KnowledgeChunk,
                distance.label("distance"),
            )
            .order_by(distance.asc())
            .limit(limit)
        )

        result = await self.db.execute(statement)

        return [
            (chunk, float(distance_value)) for chunk, distance_value in result.all()
        ]

    async def search_text(
        self, query: str, limit: int = 5
    ) -> list[tuple[KnowledgeChunk, float]]:
        if not query or not query.strip():
            raise ValueError("Search Query cannot be empty")
        if limit <= 0:
            raise ValueError("Limit must be positive")
        ts_query = func.websearch_to_tsquery(
            "english",
            query,
        )

        rank = func.ts_rank(
            KnowledgeChunk.search_vector,
            ts_query,
        )

        statement = (
            select(
                KnowledgeChunk,
                rank.label("rank"),
            )
            .where(KnowledgeChunk.search_vector.op("@@")(ts_query))
            .order_by(rank.desc())
            .limit(limit)
        )

        result = await self.db.execute(statement)

        return [(chunk, float(rank_value)) for chunk, rank_value in result.all()]
