def precision_at_k(retrieved_ids: list[str], relevant_ids: set[str], k: int) -> float:

    if k <= 0:
        raise ValueError("K must be positive")

    top_k_retrieved_ids = retrieved_ids[:k]

    count = 0

    for chunk_id in top_k_retrieved_ids:
        if chunk_id in relevant_ids:
            count += 1
    return count / k


def recall_at_k(retrieved_ids: list[str], relevant_ids: set[str], k: int) -> float:
    if k <= 0:
        raise ValueError("K must be positive")

    if len(relevant_ids) == 0:
        raise ValueError("No relevant ids provided")
    top_k_retrieved_ids = retrieved_ids[:k]

    top_k_relevant_count = sum(
        1 for chunk_id in top_k_retrieved_ids if chunk_id in relevant_ids
    )

    return top_k_relevant_count / len(relevant_ids)


def reciprocal_rank(retrieved_ids: list[str], relevant_ids: set[str]) -> float:
    for pos, chunk_id in enumerate(retrieved_ids, start=1):
        if chunk_id in relevant_ids:
            return 1 / pos
    return 0.0 


def mean_reciprocal_rank(
    results: list[tuple[list[str], set[str]]],
) -> float:
    if not results:
        return 0.0
    items = []
    for retrieved_ids, relevant_ids in results:
        items.append(reciprocal_rank(retrieved_ids, relevant_ids))
    return sum(items) / len(items)
