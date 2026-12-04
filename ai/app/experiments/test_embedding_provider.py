import asyncio

from app.providers.implementations import GeminiEmbeddingProvider


async def main():
    provider = GeminiEmbeddingProvider()

    documents = [
        "Dogs need veterinary attention.",
        "Volunteers can accept rescue assignments.",
        "Users can report injured dogs.",
    ]

    vectors = await provider.embed_documents(documents)
    print("Document embeddings:", len(vectors))

    for index, vector in enumerate(vectors):
        print(f"Document {index}: {len(vector)} dimensions")

    query = "im a user can i report a dog"
    query_vector = await provider.embed_query(query)

    print("\nQuery dimensions:", len(query_vector))


if __name__ == "__main__":
    asyncio.run(main())
