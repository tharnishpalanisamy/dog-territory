import asyncio
import math

from app.core import settings
from google import genai
from google.genai import types

MODEL = "gemini-embedding-001"
DIMENSIONS = 768

client = genai.Client(api_key=settings.gemini_api_key.get_secret_value())


def normalize(vectors: list[float]) -> list[float]:
    magnitude = math.sqrt(sum(value**2 for value in vectors))

    if magnitude == 0:
        raise ValueError("cannot normalize a zero vector")
    values = [value / magnitude for value in vectors]

    return values


def cosine_similarity(vector_a: list[float], vector_b: list[float]) -> float:
    if len(vector_a) != len(vector_b):
        raise ValueError("Vector Dimenstions must be same ")
    return sum(a * b for a, b in zip(vector_a, vector_b))


async def main():
    documents = [
        "Dogs require regular veterinary attention.",
        "Users can report injured street dogs through the platform.",
        "Volunteers can accept and complete rescue assignments.",
    ]

    query = "what does these volunteer do"

    document_response = await client.aio.models.embed_content(
        model=MODEL,
        contents=documents,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT", output_dimensionality=DIMENSIONS
        ),
    )

    document_vector = [
        normalize(embedding.values) for embedding in document_response.embeddings
    ]

    query_response = await client.aio.models.embed_content(
        model=MODEL,
        contents=query,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=DIMENSIONS,
        ),
    )

    query_vector = normalize(query_response.embeddings[0].values)

    print("Embedding dimensions:", len(query_vector))

    results = []

    for document, vector in zip(documents, document_vector):
        score = cosine_similarity(query_vector, vector)
        results.append((score, document))

    results.sort(reverse=True)
    print("\nRetrieval results:")

    for score, document in results:
        print(f"\nSimilarity: {score:.4f}")
        print("Document:", document)


if __name__ == "__main__":
    asyncio.run(main())
