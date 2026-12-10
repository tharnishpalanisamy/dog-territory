import asyncio

from app.database import get_db
from app.repository.implementation import KnowledgeChunkRepository


async def test_fts(repository):
    results = await repository.search_text(
        query="how to report a dog",
        limit=5,
    )

    for chunk, rank in results:
        print("=" * 60)
        print("Chunk ID:", chunk.id)
        print("Rank:", rank)
        print("Content:", chunk.content)


async def main():
    # Extract the actual AsyncSession from the get_db generator
    async for db in get_db():
        repo = KnowledgeChunkRepository(db)
        await test_fts(repo)
        break


if __name__ == "__main__":
    asyncio.run(main())
