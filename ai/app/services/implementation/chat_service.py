from app.providers.protocols import LLMProvider
from app.rag.context import ContextBuilder
from app.rag.prompts import RagPromptBuilder
from app.rag.retriever import KnowledgeRetriever

from .faq_answers import get_faq_answer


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

    async def chat(self, message: str, history=None) -> dict:
        faq_answer = get_faq_answer(message)
        if faq_answer is not None:
            return {**faq_answer, "model": "faq"}

        retrieved_chunks = await self.retriever.retrieve(message)

        sources = []

        for chunk, _ in retrieved_chunks:
            sources.append(
                {
                    "document": chunk.chunk_metadata.get("source", "Unknown"),
                    "category": chunk.chunk_metadata.get("category", "General"),
                }
            )

        context = self.context_builder.build(retrieved_chunks)

        prompt = self.prompt_builder.build(
            question=message,
            context=context,
        )

        contents = [
            {
                "role": "model" if item.role == "assistant" else "user",
                "parts": [{"text": item.content}],
            }
            for item in (history or [])
        ]

        contents.append(
            {
                "role": "user",
                "parts": [{"text": prompt}],
            }
        )

        result = await self.llm_provider.generate_response(contents)

        return {
            "response": result,
            "sources": sources,
        }
