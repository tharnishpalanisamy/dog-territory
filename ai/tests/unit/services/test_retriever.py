from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from app.rag.retriever import KnowledgeRetriever


@pytest.fixture
def retriever_dependencies():
    embedding_provider = SimpleNamespace(
        embed_query=AsyncMock(return_value=[0.1] * 768)
    )

    repository = SimpleNamespace(search_similar=AsyncMock(return_value=[]))

    retriever = KnowledgeRetriever(
        embedding_provider=embedding_provider,
        repository=repository,
    )

    return retriever, embedding_provider, repository


@pytest.mark.asyncio
async def test_retrieve_returns_relevant_chunks(
    retriever_dependencies,
):
    retriever, provider, repository = retriever_dependencies

    chunk = SimpleNamespace(id="chunk-1")

    repository.search_similar.return_value = [(chunk, 0.15)]

    result = await retriever.retrieve("injured dog")

    assert len(result) == 1
    assert result[0][0] == chunk
    assert result[0][1] == 0.15

    provider.embed_query.assert_awaited_once_with("injured dog")


@pytest.mark.asyncio
async def test_retrieve_filters_irrelevant_chunks(
    retriever_dependencies,
):
    retriever, _, repository = retriever_dependencies

    relevant_chunk = SimpleNamespace(id="chunk-1")
    irrelevant_chunk = SimpleNamespace(id="chunk-2")

    repository.search_similar.return_value = [
        (relevant_chunk, 0.15),
        (irrelevant_chunk, 0.45),
    ]

    result = await retriever.retrieve("injured dog")

    assert len(result) == 1
    assert result[0][0] == relevant_chunk


@pytest.mark.asyncio
async def test_retrieve_returns_empty_when_no_results(
    retriever_dependencies,
):
    retriever, _, repository = retriever_dependencies

    repository.search_similar.return_value = []

    result = await retriever.retrieve("unknown question")

    assert result == []


@pytest.mark.asyncio
async def test_retrieve_rejects_empty_query(
    retriever_dependencies,
):
    retriever, provider, repository = retriever_dependencies

    with pytest.raises(ValueError, match="Query cannot be empty"):
        await retriever.retrieve("   ")

    provider.embed_query.assert_not_awaited()
    repository.search_similar.assert_not_awaited()


@pytest.mark.asyncio
async def test_retrieve_rejects_invalid_top_k(
    retriever_dependencies,
):
    retriever, provider, repository = retriever_dependencies

    with pytest.raises(ValueError, match="top_k must be positive"):
        await retriever.retrieve("injured dog", top_k=0)

    provider.embed_query.assert_not_awaited()
    repository.search_similar.assert_not_awaited()


@pytest.mark.asyncio
async def test_retrieve_propagates_embedding_failure(
    retriever_dependencies,
):
    retriever, provider, repository = retriever_dependencies

    provider.embed_query.side_effect = RuntimeError("Embedding provider unavailable")

    with pytest.raises(RuntimeError, match="Embedding provider unavailable"):
        await retriever.retrieve("injured dog")

    repository.search_similar.assert_not_awaited()
