import asyncio
import json

from app.database import AsyncSessionLocal, engine
from app.providers.implementations import GeminiEmbeddingProvider
from app.rag.evaluation.dataset import EVALUATION_DATASET
from app.rag.evaluation.evaluator import evaluate_retrieval
from app.repository.implementation import KnowledgeChunkRepository


async def main():

    try:
        async with AsyncSessionLocal() as db:
            repository = KnowledgeChunkRepository(db)
            embedding_provider = GeminiEmbeddingProvider()

            report = await evaluate_retrieval(
                repository=repository,
                embedding_provider=embedding_provider,
                dataset=EVALUATION_DATASET,
                candidate_k=20,
                metric_k=5,
            )

            print("\n========== RAG EVALUATION REPORT ==========\n")
            print(json.dumps(report, indent=4))
            print("\n===========================================\n")

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
