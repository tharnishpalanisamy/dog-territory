from app.providers.protocols import EmbeddingProvider
from app.rag.evaluation.dataset import EvaluationExample
from app.rag.evaluation.metrics import (
    mean_reciprocal_rank,
    precision_at_k,
    recall_at_k,
)
from app.rag.hybrid_search import reciprocal_rank_fusion
from app.repository.protocol import KnowledgeChunkRepositoryProtocol


async def evaluate_retrieval(
    repository: KnowledgeChunkRepositoryProtocol,
    embedding_provider: EmbeddingProvider,
    dataset: list[EvaluationExample],
    candidate_k: int = 20,
    metric_k: int = 5,
) -> dict:

    if candidate_k <= 0 or metric_k <= 0:
        raise ValueError("K values must be positive")

    if metric_k > candidate_k:
        raise ValueError("metric_k cannot exceed candidate_k")

    if not dataset:
        raise ValueError("Evaluation dataset is empty")

    strategies = {
        "vector": [],
        "fts": [],
        "hybrid": [],
    }
    query_results = []
    for example in dataset:
        if not example.relevant_chunk_ids:
            raise ValueError(f"No relevant chunks for query: {example.query}")

        query_embedding = await embedding_provider.embed_query(example.query)

        vector_results = await repository.search_similar(
            query_embedding=query_embedding,
            limit=candidate_k,
        )

        fts_results = await repository.search_text(
            query=example.query,
            limit=candidate_k,
        )

        hybrid_results = reciprocal_rank_fusion(
            vector_results=vector_results,
            text_results=fts_results,
            limit=candidate_k,
        )

        vector_ids = [str(chunk.id) for chunk, _ in vector_results]
        fts_ids = [str(chunk.id) for chunk, _ in fts_results]
        hybrid_ids = [str(chunk.id) for chunk, _ in hybrid_results]

        relevant_ids = example.relevant_chunk_ids

        strategies["vector"].append((vector_ids, relevant_ids))
        strategies["fts"].append((fts_ids, relevant_ids))
        strategies["hybrid"].append((hybrid_ids, relevant_ids))
        query_results.append(
            {
                "query": example.query,
                "vector": vector_ids[:metric_k],
                "fts": fts_ids[:metric_k],
                "hybrid": hybrid_ids[:metric_k],
                "relevant_ids": list(relevant_ids),
            }
        )
    # Calculate metrics after evaluating every query.
    report = {}

    for strategy, results in strategies.items():
        precision_scores = []
        recall_scores = []

        for retrieved_ids, relevant_ids in results:
            precision_scores.append(
                precision_at_k(
                    retrieved_ids=retrieved_ids,
                    relevant_ids=relevant_ids,
                    k=metric_k,
                )
            )

            recall_scores.append(
                recall_at_k(
                    retrieved_ids=retrieved_ids,
                    relevant_ids=relevant_ids,
                    k=metric_k,
                )
            )

        mrr = mean_reciprocal_rank(
            [
                (retrieved_ids[:metric_k], relevant_ids)
                for retrieved_ids, relevant_ids in results
            ]
        )

        report[strategy] = {
            "precision_at_k": sum(precision_scores) / len(results),
            "recall_at_k": sum(recall_scores) / len(results),
            "mrr": mrr,
        }
        report["_query_details"] = query_results

    return report
