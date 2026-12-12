from app.providers.protocols import LLMProvider
from app.rag.context import ContextBuilder
from app.rag.prompts import RagPromptBuilder
from app.rag.retriever import KnowledgeRetriever


class ChatService:
    def __init__(
        self,
        llm_provider: LLMProvider,
        retriever: KnowledgeRetriever,
        context_builder: ContextBuilder,
        prompt_builder: RagPromptBuilder,
    ):
        self.llm_provider = llm_provider
        self.retriever = retriever
        self.context_builder = context_builder
        self.prompt_builder = prompt_builder

    async def chat(self, message: str) -> dict:
        if not message or not message.strip():
            raise ValueError("Message cannot be empty")

        retrieved_chunks = await self.retriever.retrieve(message)

        if not retrieved_chunks:
            return {
                "response": (
                    "The available Dog Territory documentation doesn't contain "
                    "enough information to answer your question."
                ),
                "sources": [],
            }

        context = self.context_builder.build(retrieved_chunks)
        if not context:
            return {
                "response": (
                    "The available Dog Territory documentation doesn't contain "
                    "enough information to answer your question."
                ),
                "sources": [],
            }

        prompt = self.prompt_builder.build(
            question=message.strip(),
            context=context,
        )
        answer = await self.llm_provider.generate_response(prompt)

        sources = []
        seen_sources: set[tuple[str, str, int | None]] = set()

        for chunk, distance in retrieved_chunks:
            metadata = chunk.chunk_metadata or {}
            source = str(metadata.get("source", "Unknown source"))
            category = str(metadata.get("category", "General"))
            page = metadata.get("page_number") or metadata.get("page")
            if page is not None:
                try:
                    page = int(page)
                except (TypeError, ValueError):
                    page = None

            key = (source, category, page)
            if key in seen_sources:
                continue
            seen_sources.add(key)

            sources.append(
                {
                    "document": source,
                    "category": category,
                    "page": page,
                    "chunk_id": str(chunk.id),
                    "relevance": round(max(0.0, 1.0 - float(distance)), 4),
                }
            )

        return {"response": answer, "sources": sources}
