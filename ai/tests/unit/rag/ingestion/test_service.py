from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from uuid import NAMESPACE_URL, uuid5

import pytest
from app.rag.ingestion.service import (
    KnowledgeIngestionService,
    PreparedKnowledgeDocument,
)


@pytest.fixture
def ingestion_dependencies():
    loader = Mock()
    chunker = Mock()

    embedding_provider = SimpleNamespace(
        embed_documents=AsyncMock(return_value=[[0.1] * 768]),
        model="gemini-embedding-001",
    )

    repository = SimpleNamespace(replace_many_documents=AsyncMock())

    service = KnowledgeIngestionService(
        loader=loader,
        chunker=chunker,
        embedding_provider=embedding_provider,
        repository=repository,
    )

    return service, loader, chunker, embedding_provider, repository


@pytest.fixture
def sample_document():
    return SimpleNamespace(
        metadata={
            "document_id": "reporting.md",
            "source": "reporting.md",
        },
        content="Users can report street dogs.",
    )


@pytest.fixture
def sample_chunk():
    return SimpleNamespace(
        content="Users can report street dogs.",
        metadata={"chunk_index": 0},
    )


@pytest.mark.asyncio
async def test_prepare_directory_success(
    ingestion_dependencies,
    sample_document,
    sample_chunk,
):
    service, loader, chunker, provider, _ = ingestion_dependencies

    loader.load_directory.return_value = [sample_document]
    chunker.split_document.return_value = [sample_chunk]

    result = await service.prepare_directory(Path("documents"))

    expected_id = uuid5(
        NAMESPACE_URL,
        "dog-territory:reporting.md",
    )

    assert len(result) == 1
    assert isinstance(result[0], PreparedKnowledgeDocument)
    assert result[0].document_id == expected_id
    assert result[0].chunks == [sample_chunk]
    assert result[0].embeddings == [[0.1] * 768]

    loader.load_directory.assert_called_once_with(Path("documents"))
    chunker.split_document.assert_called_once_with(sample_document)
    provider.embed_documents.assert_awaited_once_with([sample_chunk.content])


@pytest.mark.asyncio
async def test_prepare_directory_empty(
    ingestion_dependencies,
):
    service, loader, chunker, provider, _ = ingestion_dependencies

    loader.load_directory.return_value = []

    result = await service.prepare_directory(Path("empty"))

    assert result == []

    chunker.split_document.assert_not_called()
    provider.embed_documents.assert_not_awaited()


@pytest.mark.asyncio
async def test_prepare_directory_skips_documents_without_chunks(
    ingestion_dependencies,
    sample_document,
):
    service, loader, chunker, provider, _ = ingestion_dependencies

    loader.load_directory.return_value = [sample_document]
    chunker.split_document.return_value = []

    result = await service.prepare_directory(Path("documents"))

    assert result == []
    provider.embed_documents.assert_not_awaited()


@pytest.mark.asyncio
async def test_prepare_directory_propagates_embedding_failure(
    ingestion_dependencies,
    sample_document,
    sample_chunk,
):
    service, loader, chunker, provider, _ = ingestion_dependencies

    loader.load_directory.return_value = [sample_document]
    chunker.split_document.return_value = [sample_chunk]

    provider.embed_documents.side_effect = RuntimeError(
        "Embedding provider unavailable"
    )

    with pytest.raises(RuntimeError, match="Embedding provider unavailable"):
        await service.prepare_directory(Path("documents"))


@pytest.mark.asyncio
async def test_prepare_directory_embedding_count_mismatch(
    ingestion_dependencies,
    sample_document,
    sample_chunk,
):
    service, loader, chunker, provider, _ = ingestion_dependencies

    loader.load_directory.return_value = [sample_document]
    chunker.split_document.return_value = [sample_chunk]

    provider.embed_documents.return_value = []

    with pytest.raises(ValueError, match="Embedding count mismatch"):
        await service.prepare_directory(Path("documents"))


@pytest.mark.asyncio
async def test_persist_documents_success(
    ingestion_dependencies,
    sample_chunk,
):
    service, _, _, _, repository = ingestion_dependencies

    prepared = PreparedKnowledgeDocument(
        document_id=uuid5(NAMESPACE_URL, "dog-territory:reporting.md"),
        chunks=[sample_chunk],
        embeddings=[[0.1] * 768],
    )

    result = await service.persist_documents([prepared])

    assert result == {
        "documents_processed": 1,
        "chunks_created": 1,
    }

    repository.replace_many_documents.assert_awaited_once_with(
        documents=[
            (
                prepared.document_id,
                prepared.chunks,
                prepared.embeddings,
            )
        ],
        embedding_model="gemini-embedding-001",
    )


@pytest.mark.asyncio
async def test_persist_multiple_documents(
    ingestion_dependencies,
    sample_chunk,
):
    service, _, _, _, repository = ingestion_dependencies

    prepared_documents = [
        PreparedKnowledgeDocument(
            document_id=uuid5(NAMESPACE_URL, f"document-{i}"),
            chunks=[sample_chunk, sample_chunk],
            embeddings=[[0.1] * 768, [0.2] * 768],
        )
        for i in range(2)
    ]

    result = await service.persist_documents(prepared_documents)

    assert result == {
        "documents_processed": 2,
        "chunks_created": 4,
    }

    repository.replace_many_documents.assert_awaited_once()


@pytest.mark.asyncio
async def test_persist_empty_documents(
    ingestion_dependencies,
):
    service, _, _, _, repository = ingestion_dependencies

    result = await service.persist_documents([])

    assert result == {
        "documents_processed": 0,
        "chunks_created": 0,
    }

    repository.replace_many_documents.assert_not_awaited()
