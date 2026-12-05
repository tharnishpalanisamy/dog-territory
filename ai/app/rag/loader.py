from pathlib import Path

from app.rag.document import Document


class MarkDownDocumentLoader:
    def load_directory(self, directory: Path) -> list[Document]:

        if not directory.exists():
            raise FileNotFoundError(f"Knowledge directory not found: {directory}")

        if not directory.is_dir():
            raise NotADirectoryError(f"Expected a directory: {directory}")

        documents: list[Document] = []

        for file_path in sorted(directory.rglob("*.md")):
            content = file_path.read_text(encoding="utf-8").strip()
            if not content:
                continue

            relative_path = file_path.relative_to(directory)

            category = (
                relative_path.parts[0] if len(relative_path.parts) > 1 else "general"
            )

            document = Document(
                content=content,
                metadata={
                    "document_id": relative_path.as_posix(),
                    "source": file_path.name,
                    "category": category,
                    "file_type": "markdown",
                },
            )

            documents.append(document)
        return documents
