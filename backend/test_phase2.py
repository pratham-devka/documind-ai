import sys
import time
import uuid
from pathlib import Path

from services.pdf_loader import extract_pages
from services.chunking import chunk_pages
from services.embeddings import embed_texts
from services import vector_store


def ingest(pdf_path: str) -> None:
    path = Path(pdf_path)
    if not path.exists():
        raise SystemExit(f"ERROR: file not found -> {path}")

    print(f"Reading PDF: {path.name}")
    pages = extract_pages(path.read_bytes())
    print(f"Pages with text: {len(pages)}")

    chunks = chunk_pages(pages)
    print(f"Chunks created: {len(chunks)}")
    print(f"Chunk 0 (page {chunks[0]['page']}) starts with: {chunks[0]['text'][:150]}...")

    print("Loading embedding model (first run downloads ~80 MB, please wait)...")
    start = time.time()
    vectors = embed_texts([c["text"] for c in chunks])
    print(f"Embedded {len(vectors)} chunks in {time.time() - start:.1f}s")
    print(f"Numbers per embedding: {len(vectors[0])}")

    document_id = uuid.uuid4().hex[:8]
    vector_store.add_document(document_id, path.name, chunks, vectors)
    print(f"Stored with document_id = {document_id}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        ingest(sys.argv[1])
    print("\nTotal chunks in ChromaDB:", vector_store.count_chunks())
    print("Documents in ChromaDB:")
    for doc in vector_store.list_documents():
        print("  ", doc)