from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from app.services.implementation import ChatService


@pytest.fixture
def chat_dependencies():
    llm_provider = SimpleNamespace(
        generate_response=AsyncMock(return_value="Generated answer")
    )

    retriever = SimpleNamespace(retrieve=AsyncMock())

    context_builder = SimpleNamespace(
        build=Mock(return_value="Retrieved knowledge context")
    )

    prompt_builder = SimpleNamespace(build=Mock(return_value="Constructed prompt"))

    service = ChatService(
        llm_provider=llm_provider,
        retriever=retriever,
        context_builder=context_builder,
        prompt_builder=prompt_builder,
    )

    return {
        "service": service,
        "llm": llm_provider,
        "retriever": retriever,
        "context_builder": context_builder,
        "prompt_builder": prompt_builder,
    }


@pytest.fixture
def sample_chunk():
    return SimpleNamespace(
        id="chunk-123",
        content="Users can report dogs through Dog Territory.",
        chunk_metadata={
            "source": "reporting.md",
            "category": "platform",
        },
    )


@pytest.mark.asyncio
async def test_chat_success(chat_dependencies, sample_chunk):
    deps = chat_dependencies

    deps["retriever"].retrieve.return_value = [(sample_chunk, 0.12)]

    result = await deps["service"].chat("How can I report a dog?")

    assert result["response"] == "Generated answer"

    assert result["sources"] == [
        {
            "document": "reporting.md",
            "category": "platform",
        }
    ]

    deps["retriever"].retrieve.assert_awaited_once_with("How can I report a dog?")

    deps["llm"].generate_response.assert_awaited_once_with("Constructed prompt")


@pytest.mark.asyncio
async def test_chat_no_retrieved_chunks(chat_dependencies):
    deps = chat_dependencies

    deps["retriever"].retrieve.return_value = []

    result = await deps["service"].chat("What is the registration fee?")

    assert "doesn't contain enough information" in result["response"]
    assert result["sources"] == []

    deps["llm"].generate_response.assert_not_awaited()
    deps["context_builder"].build.assert_not_called()
    deps["prompt_builder"].build.assert_not_called()


@pytest.mark.asyncio
async def test_chat_returns_correct_sources(
    chat_dependencies,
):
    deps = chat_dependencies

    chunk_one = SimpleNamespace(
        id="chunk-1",
        chunk_metadata={
            "source": "injured_dog.md",
            "category": "animal_welfare",
        },
    )

    chunk_two = SimpleNamespace(
        id="chunk-2",
        chunk_metadata={
            "source": "vaccination.md",
            "category": "animal_welfare",
        },
    )

    deps["retriever"].retrieve.return_value = [
        (chunk_one, 0.1),
        (chunk_two, 0.2),
    ]

    result = await deps["service"].chat("Test question")

    assert result["sources"] == [
        {
            "document": "injured_dog.md",
            "category": "animal_welfare",
        },
        {
            "document": "vaccination.md",
            "category": "animal_welfare",
        },
    ]


@pytest.mark.asyncio
async def test_chat_builds_prompt_with_context(
    chat_dependencies,
    sample_chunk,
):
    deps = chat_dependencies

    deps["retriever"].retrieve.return_value = [(sample_chunk, 0.12)]

    await deps["service"].chat("How can I report a dog?")

    deps["context_builder"].build.assert_called_once_with([(sample_chunk, 0.12)])

    deps["prompt_builder"].build.assert_called_once_with(
        question="How can I report a dog?",
        context="Retrieved knowledge context",
    )


@pytest.mark.asyncio
async def test_chat_propagates_llm_failure(
    chat_dependencies,
    sample_chunk,
):
    deps = chat_dependencies

    deps["retriever"].retrieve.return_value = [(sample_chunk, 0.12)]

    deps["llm"].generate_response.side_effect = RuntimeError("Gemini API unavailable")

    with pytest.raises(RuntimeError, match="Gemini API unavailable"):
        await deps["service"].chat("How can I report a dog?")
