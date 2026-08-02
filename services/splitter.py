"""
services/splitter.py
---------------------
Breaks the full resume text into smaller "chunks" so the LLM and the
vector database can work with them more effectively.

We use LangChain's RecursiveCharacterTextSplitter, which tries to split
on paragraph breaks first, then sentences, then words - keeping related
text together as much as possible.
"""

from langchain.text_splitter import RecursiveCharacterTextSplitter


def split_text_into_chunks(text: str, chunk_size: int = 500, chunk_overlap: int = 50) -> list[str]:
    """
    Splits resume text into overlapping chunks.

    Args:
        text: full resume text
        chunk_size: max characters per chunk
        chunk_overlap: how many characters overlap between chunks
                       (helps preserve context across chunk boundaries)

    Returns:
        List of text chunks
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ".", " ", ""],
    )

    chunks = splitter.split_text(text)
    return chunks
