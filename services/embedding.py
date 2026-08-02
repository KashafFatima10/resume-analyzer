"""
services/embedding.py
----------------------
Converts text chunks into numeric vectors (embeddings) so that ChromaDB
can compare them by meaning/similarity instead of exact keyword match.

We use `sentence-transformers` (Hugging Face) with the "all-MiniLM-L6-v2"
model. This is:
- 100% free
- Runs locally on CPU (no API key, no internet needed after first download)
- Small (~80MB) and fast
"""

import os
from functools import lru_cache
from sentence_transformers import SentenceTransformer

EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    """
    Loads the embedding model once and reuses it (cached) so we don't
    reload it from disk on every request.
    """
    return SentenceTransformer(EMBEDDING_MODEL_NAME)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """
    Converts a list of text chunks into a list of embedding vectors.

    Args:
        texts: list of strings (chunks)

    Returns:
        list of embedding vectors (list of floats), same order as input
    """
    model = get_embedding_model()
    embeddings = model.encode(texts, show_progress_bar=False)
    return embeddings.tolist()


def embed_query(query: str) -> list[float]:
    """
    Converts a single query string into an embedding vector.
    """
    model = get_embedding_model()
    return model.encode([query], show_progress_bar=False)[0].tolist()
