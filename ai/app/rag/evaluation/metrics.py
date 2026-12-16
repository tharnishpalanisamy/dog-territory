def precision_at_k(
    retrieved_ids: list[str],
    relevant_ids: set[str],
    k: int,
) -> float:

    if k <= 0:
        raise ValueError("K must be positive")

    return sum(chunk_id in relevant_ids for chunk_id in retrieved_ids[:k]) / k


def recall_at_k(
    retrieved_ids: list[str],
    relevant_ids: set[str],
    k: int,
) -> float:

    if k <= 0:
        raise ValueError("K must be positive")

    if not relevant_ids:
        raise ValueError("No relevant ids provided")

    return sum(chunk_id in relevant_ids for chunk_id in retrieved_ids[:k]) / len(
        relevant_ids
    )


def reciprocal_rank(
    retrieved_ids: list[str],
    relevant_ids: set[str],
) -> float:

    for rank, chunk_id in enumerate(retrieved_ids, start=1):
        if chunk_id in relevant_ids:
            return 1 / rank

    return 0.0


def mean_reciprocal_rank(
    results: list[tuple[list[str], set[str]]],
) -> float:

    if not results:
        return 0.0

    return sum(
        reciprocal_rank(retrieved_ids, relevant_ids)
        for retrieved_ids, relevant_ids in results
    ) / len(results)
