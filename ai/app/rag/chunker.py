from app.rag.document import Document


class RecursiveCharacterChunker:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 150):

        if not isinstance(chunk_size, int) or isinstance(chunk_size, bool):
            raise TypeError("chunk_size must be an integer")

        if not isinstance(chunk_overlap, int) or isinstance(chunk_overlap, bool):
            raise TypeError("chunk_overlap must be an integer")
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")

        if chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError(
                "chunk_overlap must be non-negative and smaller than chunk_size"
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        self.separators = [
            "\n\n",
            "\n",
            ". ",
            " ",
            "",
        ]

    def _split_recursive(self, text: str, separators: list[str]) -> list[str]:
        if len(text) <= self.chunk_size:
            return [text]

        if not separators:
            return [text]

        separator = separators[0]
        remaining_separators = separators[1:]

        if separator == "":
            return [
                text[i : i + self.chunk_size]
                for i in range(0, len(text), self.chunk_size)
            ]

        if separator not in text:
            return self._split_recursive(
                text,
                remaining_separators,
            )

        parts = text.split(separator)

        segments = [part + separator for part in parts[:-1]]

        if parts[-1]:
            segments.append(parts[-1])

        result = []

        for segment in segments:
            if len(segment) <= self.chunk_size:
                result.append(segment)
            else:
                result.extend(
                    self._split_recursive(
                        segment,
                        remaining_separators,
                    )
                )
        return result

    def _merge_splits(self, splits: list[str]) -> list[str]:
        chunks = []
        current = []

        for split in splits:
            if len(split) > self.chunk_size:
                raise ValueError("Split exceeds chunk_size")

            candidate = "".join(current) + split

            if current and len(candidate) > self.chunk_size:
                chunk = "".join(current).strip()

                if chunk:
                    chunks.append(chunk)

                # Retain previous splits for overlap.
                while current and len("".join(current)) > self.chunk_overlap:
                    current.pop(0)

                # Remove more splits if necessary to fit incoming split.
                while current and len("".join(current)) + len(split) > self.chunk_size:
                    current.pop(0)

            current.append(split)

        final_chunk = "".join(current).strip()

        if final_chunk:
            chunks.append(final_chunk)

        return chunks

    def split_document(self, document: Document) -> list[Document]:
        if not document.content.strip():
            return []

        splits = self._split_recursive(document.content.strip(), self.separators)

        text_chunks = self._merge_splits(splits)

        documents = []
        document_id = document.metadata.get("document_id")

        if not document_id:
            raise ValueError("Document must have a document_id")

        for index, chunk in enumerate(text_chunks):
            metadata = {
                **document.metadata,
                "chunk_index": index,
                "chunk_id": f"{document_id}::chunk-{index}",
            }
            doc = Document(content=chunk, metadata=metadata)
            documents.append(doc)
        return documents
