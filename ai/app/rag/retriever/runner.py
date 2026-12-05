import asyncio

from app.database import AsyncSessionLocal, engine
from app.dependencies.rag import get_knowledge_retriever


async def main():

    query = "How can volunteers participate in dog rescue operations?"

    try:
        async with AsyncSessionLocal() as session:
            retriever = get_knowledge_retriever(session)

            results = await retriever.retrieve(
                query=query,
                top_k=5,
            )

            print(f"\nQuery: {query}")
            print(f"Retrieved chunks: {len(results)}")

            for index, (chunk, distance) in enumerate(results, start=1):
                print(f"\n--- Result {index} ---")
                print(f"Document ID: {chunk.document_id}")
                print(f"Chunk index: {chunk.chunk_index}")
                print(f"Cosine distance: {distance:.4f}")
                print(f"Content:\n{chunk.content}")

    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
