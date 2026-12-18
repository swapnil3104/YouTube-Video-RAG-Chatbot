"""RAG retriever for YouTube Video RAG Chatbot."""

import os
from typing import Dict, List, Optional, Tuple

from dotenv import load_dotenv

from app.embeddings.embedder import embed_query
from app.vectorstore.chroma_db import search_chunks

load_dotenv()

# Configuration
RETRIEVER_TOP_K = int(os.getenv("RETRIEVER_TOP_K", "4"))


def retrieve(
    question: str,
    video_id: str,
    top_k: Optional[int] = None,
) -> Tuple[List[Dict], bool]:
    """Retrieve relevant transcript chunks for a user question.

    Args:
        question: User's natural-language question.
        video_id: Active video ID to restrict retrieval to.
        top_k: Number of top chunks to retrieve.

    Returns:
        Tuple of (retrieved_chunks, has_sufficient_context).

    Raises:
        ValueError: If video_id is empty or invalid.
    """
    if not video_id:
        raise ValueError("Video ID must be provided for retrieval")

    if not question or not question.strip():
        return [], False

    k = top_k if top_k is not None else int(os.getenv("RETRIEVER_TOP_K", str(RETRIEVER_TOP_K)))
    cleaned_question = question.strip()

    # Generate query embedding with the configured Ollama embedding model
    query_embedding = embed_query(cleaned_question)
    if query_embedding is None:
        return [], False

    # Search ChromaDB with video filter using the query embedding
    retrieved = search_chunks(
        query=cleaned_question,
        video_id=video_id,
        top_k=k,
        query_embedding=query_embedding,
    )

    if not retrieved:
        return [], False

    threshold = float(os.getenv("RELEVANCE_DISTANCE_THRESHOLD", "1.0"))
    has_sufficient_context = _check_relevance(retrieved, distance_threshold=threshold)
    if not has_sufficient_context:
        return retrieved, False

    relevant_chunks = [
        chunk for chunk in retrieved
        if chunk.get("distance", 1.0) <= threshold
    ]
    return relevant_chunks or retrieved, True


def _check_relevance(
    chunks: List[Dict],
    distance_threshold: float = 1.0,
) -> bool:
    """Check if retrieved chunks meet a relevance threshold.

    Args:
        chunks: List of retrieved chunk results with 'distance' keys.
        distance_threshold: Maximum acceptable distance for relevance.
            For cosine distance in [0, 2], 0 is identical and 2 is opposite.

    Returns:
        True if at least one chunk meets the relevance threshold.
    """
    if not chunks:
        return False

    for chunk in chunks:
        distance = chunk.get("distance", 1.0)
        if distance <= distance_threshold:
            return True

    return False