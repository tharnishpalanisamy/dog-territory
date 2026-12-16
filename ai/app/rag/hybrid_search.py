from app.rag.models import KnowledgeChunk


def reciprocal_rank_fusion(
    vector_results: list[tuple[KnowledgeChunk, float]],
    text_results: list[tuple[KnowledgeChunk, float]],
    limit: int = 5,
    k: int = 60,
) -> list[tuple[KnowledgeChunk, float]]:

    if limit <= 0:
        raise ValueError("Limit must be positive")

    if k <= 0:
        raise ValueError("k must be positive")

    fused_scores = {}

    result_lists = [vector_results, text_results]

    for result_list in result_lists:
        for rank, (chunk, _) in enumerate(result_list, start=1):
            chunk_id = chunk.id

            if chunk_id not in fused_scores:
                fused_scores[chunk_id] = {
                    "chunk": chunk,
                    "score": 0.0,
                }

            fused_scores[chunk_id]["score"] += 1 / (k + rank)

    ranked_results = sorted(
        fused_scores.values(),
        key=lambda item: item["score"],
        reverse=True,
    )

    return [(item["chunk"], item["score"]) for item in ranked_results[:limit]]
