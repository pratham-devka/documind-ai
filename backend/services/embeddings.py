import numpy as np
from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2

# all-MiniLM-L6-v2 packaged by ChromaDB (same model, runs with ONNX Runtime).
# It is created once and reused, because loading is slow.
_embedder = None


def get_embedder():
    global _embedder
    if _embedder is None:
        _embedder = ONNXMiniLM_L6_V2()
    return _embedder


def embed_texts(texts):
    """Turn a list of texts into a list of 384-number vectors."""
    vectors = np.array(get_embedder()(texts), dtype="float32")
    # Normalise to length 1 so cosine similarity scores are consistent
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    vectors = vectors / np.clip(norms, 1e-12, None)
    return vectors.tolist()


def embed_query(text):
    """Embed a single question (used in Phase 3)."""
    return embed_texts([text])[0]