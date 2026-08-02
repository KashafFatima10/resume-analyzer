"""
services/retriever.py
-----------------------
Thin layer that decides WHAT context to pull from the vector store
before we ask the LLM to analyze the resume.

For a full resume analysis, we generally want the ENTIRE resume as
context (not just top-k chunks) so the LLM doesn't miss anything.
But we expose a targeted retriever too, for future features like
"ask a question about my resume".
"""

from services.vector_store import get_all_chunks, query_relevant_chunks


def get_full_resume_context(resume_id: str) -> str:
    """
    Returns the whole resume (all chunks stitched back together) as
    one string - used for the main analysis prompt.
    """
    chunks = get_all_chunks(resume_id)
    return "\n\n".join(chunks)


def get_relevant_context(resume_id: str, question: str, top_k: int = 5) -> str:
    """
    Returns only the chunks most relevant to a specific question -
    used for future Q&A-style features.
    """
    chunks = query_relevant_chunks(resume_id, question, top_k=top_k)
    return "\n\n".join(chunks)
