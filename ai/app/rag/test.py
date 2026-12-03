from pathlib import Path

from app.rag.loader import MarkDownDocumentLoader

loader = MarkDownDocumentLoader()
knowledge_dir = Path("knowledge")

documents = loader.load_directory(knowledge_dir) 

print(f"Loaded {len(documents)} documents")

for document in documents:
    print("\n--------------------")
    print("Content:", document.content)
    print("Metadata:", document.metadata)