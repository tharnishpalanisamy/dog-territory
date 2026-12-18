from types import SimpleNamespace

import pytest
from app.rag.hybrid_search import reciprocal_rank_fusion


@pytest.fixture
def chunks():
    return {
        "A": SimpleNamespace(id="A"),
        "B": SimpleNamespace(id="B"),
        "C": SimpleNamespace(id="C"),
    }


def test_rrf_combines_vector_and_text_results(chunks):
    vector_results = [
        (chunks["A"], 0.1),
        (chunks["B"], 0.2),
    ]

    text_results = [
        (chunks["B"], 0.8),
        (chunks["C"], 0.6),
    ]

    result = reciprocal_rank_fusion(
        vector_results,
        text_results,
    )

    ids = [chunk.id for chunk, _ in result]

    assert ids[0] == "B"
    assert set(ids) == {"A", "B", "C"}


def test_rrf_ranks_common_chunk_higher(chunks):
    vector_results = [
        (chunks["A"], 0.1),
        (chunks["B"], 0.2),
    ]

    text_results = [
        (chunks["B"], 0.8),
        (chunks["A"], 0.6),
    ]

    result = reciprocal_rank_fusion(
        vector_results,
        text_results,
    )

    ids = [chunk.id for chunk, _ in result]

    assert ids[0] == "A"
    assert ids[1] == "B"


def test_rrf_handles_empty_results(chunks):
    result = reciprocal_rank_fusion(
        vector_results=[],
        text_results=[],
    )

    assert result == []


def test_rrf_handles_single_result_list(chunks):
    result = reciprocal_rank_fusion(
        vector_results=[(chunks["A"], 0.1)],
        text_results=[],
    )

    assert len(result) == 1
    assert result[0][0].id == "A"


def test_rrf_respects_limit(chunks):
    result = reciprocal_rank_fusion(
        vector_results=[
            (chunks["A"], 0.1),
            (chunks["B"], 0.2),
            (chunks["C"], 0.3),
        ],
        text_results=[],
        limit=2,
    )

    assert len(result) == 2


def test_rrf_rejects_invalid_limit():
    with pytest.raises(ValueError, match="Limit must be positive"):
        reciprocal_rank_fusion([], [], limit=0)


def test_rrf_rejects_invalid_k():
    with pytest.raises(ValueError, match="k must be positive"):
        reciprocal_rank_fusion([], [], k=0)
