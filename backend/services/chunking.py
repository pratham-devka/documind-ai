import config


def chunk_pages(pages, chunk_words=config.CHUNK_WORDS, overlap_words=config.CHUNK_OVERLAP_WORDS):
    """Split each page into overlapping chunks. Every chunk remembers its page number."""
    if overlap_words >= chunk_words:
        raise ValueError("Overlap must be smaller than chunk size.")

    step = chunk_words - overlap_words  # how far the window moves each time
    chunks = []

    for p in pages:
        words = p["text"].split()
        start = 0
        while start < len(words):
            piece = words[start:start + chunk_words]
            chunks.append({
                "text": " ".join(piece),
                "page": p["page"],
                "chunk_index": len(chunks),
            })
            if start + chunk_words >= len(words):  # reached the end of this page
                break
            start += step
    return chunks