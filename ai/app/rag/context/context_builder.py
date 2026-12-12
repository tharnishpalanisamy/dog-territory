from app.rag.models import KnowledgeChunk


class ContextBuilder:
    def build(self, retrieved_chunks: list[tuple[KnowledgeChunk, float]]) -> str:
        if not retrieved_chunks:
            return ""

        context_parts = []

        for index, (chunk, distance) in enumerate(retrieved_chunks, start=1):
            source = chunk.chunk_metadata.get(
                "source",
                "Unknown source",
            )

            category = chunk.chunk_metadata.get(
                "category",
                "General",
            )

            context_parts.append(
                f"""    
[Document {index}] 
Source:{source} 
Category:{category} 
Content:
{chunk.content}
"""
            )

        return "\n".join(context_parts)
