# from pathlib import Path

# from app.rag.loader import MarkDownDocumentLoader

# loader = MarkDownDocumentLoader()
# knowledge_dir = Path("knowledge")

# documents = loader.load_directory(knowledge_dir)

# print(f"Loaded {len(documents)} documents")

# for document in documents:
#     print("\n--------------------")
#     print("Content:", document.content)
#     print("Metadata:", document.metadata)


from pathlib import Path

from app.rag.chunker import RecursiveCharacterChunker
from app.rag.loader import MarkDownDocumentLoader

loader = MarkDownDocumentLoader()
documents = loader.load_directory(Path("knowledge"))

chunker = RecursiveCharacterChunker(chunk_overlap=10, chunk_size=200)

for document in documents :
    chunks = chunker.split_document(document)

    print(f"\nDocument: {document.metadata['source']}")
    print(f"Total chunks: {len(chunks)}") 

    for chunk in chunks:
        print("\n---------------------")
        print("Chunk ID:", chunk.metadata["chunk_id"])
        print("Chunk index:", chunk.metadata["chunk_index"])
        print("Characters:", len(chunk.content))
        print("Content:", chunk.content)

