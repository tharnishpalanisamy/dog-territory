import asyncio

from app.database import get_db
from app.dependencies.rag import get_knowledge_retriever
from app.rag.context.context_builder import ContextBuilder
from app.rag.retriever.retriever import KnowledgeRetriever


async def main():
    # Open the async database session from get_db()
    async for db in get_db():
        knowledge_retriever: KnowledgeRetriever = get_knowledge_retriever(db)

        retrieved_knowledge = await knowledge_retriever.retrieve(
            query="how to win in wrestling", top_k=1
        )

        builder = ContextBuilder()
        print(builder.build(retrieved_knowledge))
        break


if __name__ == "__main__":
    asyncio.run(main())
