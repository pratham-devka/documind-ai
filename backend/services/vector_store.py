import chromadb

import config

_collection = None


def get_collection():
    """Open (or create) the ChromaDB collection stored on disk in backend/chroma_db."""
    global _collection
    if _collection is None:
        client = chromadb.PersistentClient(path=config.CHROMA_DIR)
        _collection = client.get_or_create_collection(
            name=config.COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},  # compare by cosine similarity
        )
    return _collection


def add_document(document_id, filename, chunks, embeddings):
    """Save chunks + their embeddings + labels (filename, page) in ChromaDB."""
    get_collection().add(
        ids=[f"{document_id}_{c['chunk_index']}" for c in chunks],
        documents=[c["text"] for c in chunks],
        embeddings=embeddings,
        metadatas=[
            {
                "document_id": document_id,
                "filename": filename,
                "page": c["page"],
                "chunk_index": c["chunk_index"],
            }
            for c in chunks
        ],
    )


def count_chunks():
    return get_collection().count()


def list_documents():
    """One summary row per uploaded document."""
    data = get_collection().get(include=["metadatas"])
    docs = {}
    for m in data["metadatas"]:
        d = docs.setdefault(
            m["document_id"],
            {"document_id": m["document_id"], "filename": m["filename"], "chunks": 0, "pages": set()},
        )
        d["chunks"] += 1
        d["pages"].add(m["page"])
    return [
        {"document_id": d["document_id"], "filename": d["filename"], "chunks": d["chunks"], "pages": len(d["pages"])}
        for d in docs.values()
    ]


def search(query_embedding, top_k=config.TOP_K):
    """Find the top_k chunks whose meaning is closest to the question.

    Returns a list of {"text", "filename", "page", "score"}; a higher score means a closer match.
    """
    total = count_chunks()
    if total == 0:
        return []
    result = get_collection().query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, total),
        include=["documents", "metadatas", "distances"],
    )
    hits = []
    for text, meta, distance in zip(result["documents"][0], result["metadatas"][0], result["distances"][0]):
        hits.append({
            "text": text,
            "filename": meta["filename"],
            "page": meta["page"],
            "score": round(1 - distance, 3),  # Chroma returns distance; similarity = 1 - distance
        })
    return hits


def delete_document(document_id):
    """Delete every chunk of one document. Returns how many chunks were removed."""
    found = get_collection().get(where={"document_id": document_id}, include=[])
    ids = found["ids"]
    if ids:
        get_collection().delete(ids=ids)
    return len(ids)