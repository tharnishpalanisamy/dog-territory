from app.rag.models import KnowledgeChunk


class ContextBuilder:
    """Format every retrieved chunk into a bounded, traceable prompt context."""

    def __init__(self, max_context_chars: int = 20_000) -> None:
        if max_context_chars <= 0:
            raise ValueError("max_context_chars must be positive")
        self.max_context_chars = max_context_chars

    def build(self, retrieved_chunks: list[tuple[KnowledgeChunk, float]]) -> str:
        if not retrieved_chunks:
            return ""

        context_parts: list[str] = []
        used_chars = 0

        for index, (chunk, distance) in enumerate(retrieved_chunks, start=1):
            metadata = chunk.chunk_metadata or {}
            source = metadata.get("source", "Unknown source")
            category = metadata.get("category", "General")
            page = metadata.get("page_number") or metadata.get("page")

            header = (
                f"[Source {index}]\n"
                f"Source: {source}\n"
                f"Category: {category}\n"
            )
            if page is not None:
                header += f"Page: {page}\n"

            body = f"Content:\n{chunk.content.strip()}\n"
            block = f"{header}{body}"
            remaining = self.max_context_chars - used_chars
            if remaining <= 0:
                break
            if len(block) > remaining:
                # Do not append a partial source block: citations must refer to
                # content that was actually supplied to the model.
                break

            context_parts.append(block)
            used_chars += len(block)

        return "\n".join(context_parts)
