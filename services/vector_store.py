"""
services/vector_store.py
-------------------------
Wraps all interactions with ChromaDB - our free, local, open-source
vector database. Each resume gets its own "collection" (identified by
a session/resume id) so multiple users/resumes don't mix together.
"""

import os
import chromadb
from services.embedding import embed_texts, embed_query

CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./chroma_db")

# Persistent client -> data survives server restarts
_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)


def _collection_name(resume_id: str) -> str:
    return f"resume_{resume_id}"


def store_chunks(resume_id: str, chunks: list[str]) -> None:
    """
    Embeds each chunk and stores it in a ChromaDB collection unique to
    this resume_id.
    """
    # Fresh collection each time a resume is (re)uploaded
    try:
        _client.delete_collection(_collection_name(resume_id))
    except Exception:
        pass

    collection = _client.create_collection(name=_collection_name(resume_id))

    embeddings = embed_texts(chunks)
    ids = [f"{resume_id}_chunk_{i}" for i in range(len(chunks))]

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
    )


def query_relevant_chunks(resume_id: str, query: str, top_k: int = 5) -> list[str]:
    """
    Given a question, returns the most relevant chunks from this resume's
    collection using vector similarity search (the "R" in RAG).
    """
    collection = _client.get_collection(name=_collection_name(resume_id))
    query_embedding = embed_query(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()) or 1,
    )

    documents = results.get("documents", [[]])[0]
    return documents


def get_all_chunks(resume_id: str) -> list[str]:
    """
    Returns every stored chunk for a resume (used when we want the LLM
    to see the whole resume rather than just top-k relevant pieces).
    """
    collection = _client.get_collection(name=_collection_name(resume_id))
    data = collection.get()
    return data.get("documents", [])
