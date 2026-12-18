"""Ollama embedding service for YouTube Video RAG Chatbot."""

import os
from typing import List, Optional

import requests
from dotenv import load_dotenv

from app import ensure_local_no_proxy

load_dotenv()
ensure_local_no_proxy()

# Default configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")


class OllamaEmbeddingError(Exception):
    """Raised when Ollama embedding operations fail."""


class OllamaConnectionError(OllamaEmbeddingError):
    """Raised when Ollama service is not accessible."""


def get_embedding_model_name() -> str:
    """Return the configured embedding model name.

    Returns:
        Model name string (e.g., "nomic-embed-text").
    """
    return os.getenv("EMBEDDING_MODEL", EMBEDDING_MODEL)


def get_base_url() -> str:
    """Return the Ollama service base URL.

    Returns:
        Base URL string (e.g., "http://localhost:11434").
    """
    return os.getenv("OLLAMA_BASE_URL", OLLAMA_BASE_URL).rstrip("/")


def _embed_via_legacy_endpoint(
    base_url: str,
    model_name: str,
    texts: List[str],
) -> List[List[float]]:
    """Fallback for older Ollama versions using /api/embeddings with 'prompt'."""
    endpoint = f"{base_url}/api/embeddings"
    embeddings: List[List[float]] = []

    for text in texts:
        response = requests.post(
            endpoint,
            json={"model": model_name, "prompt": text},
            timeout=120,
        )
        if response.status_code != 200:
            raise OllamaEmbeddingError(
                f"Ollama embedding failed with status {response.status_code}: "
                f"{response.text}"
            )
        result = response.json()
        embedding = result.get("embedding")
        if not isinstance(embedding, list) or not embedding:
            raise OllamaEmbeddingError(f"No embedding in response: {result}")
        embeddings.append(embedding)

    return embeddings


def get_embedding(texts: List[str]) -> Optional[List[List[float]]]:
    """Generate embeddings for a list of texts using Ollama.

    Args:
        texts: List of text strings to embed.

    Returns:
        List of embedding vectors, one per input text.

    Raises:
        OllamaConnectionError: If Ollama service is not accessible.
        OllamaEmbeddingError: If the model is not available or errors occur.
    """
    if not texts:
        return []

    ensure_local_no_proxy()
    model_name = get_embedding_model_name()
    base_url = get_base_url()
    endpoint = f"{base_url}/api/embed"

    try:
        payload = {
            "model": model_name,
            "input": texts,
        }
        response = requests.post(endpoint, json=payload, timeout=120)

        if response.status_code == 404:
            return _embed_via_legacy_endpoint(base_url, model_name, texts)

        if response.status_code != 200:
            raise OllamaEmbeddingError(
                f"Ollama embedding failed with status {response.status_code}: "
                f"{response.text}"
            )

        result = response.json()
        embeddings = result.get("embeddings")

        if embeddings is None and len(texts) == 1 and "embedding" in result:
            embeddings = [result["embedding"]]

        if (
            not isinstance(embeddings, list)
            or len(embeddings) != len(texts)
            or any(not isinstance(vec, list) or not vec for vec in embeddings)
        ):
            raise OllamaEmbeddingError(
                f"Invalid embeddings in response for {len(texts)} inputs: {result}"
            )

        return embeddings

    except requests.ConnectionError:
        raise OllamaConnectionError(
            f"Cannot connect to Ollama at {base_url}. "
            "Ensure Ollama service is running."
        )
    except OllamaEmbeddingError:
        raise
    except Exception as e:
        raise OllamaEmbeddingError(f"Embedding error: {str(e)}")


def embed_query(query: str) -> Optional[List[float]]:
    """Generate an embedding for a user question/query.

    Args:
        query: The user's question or search query.

    Returns:
        Embedding vector for the query, or None if generation fails.
    """
    if not query or not query.strip():
        return None
    embeddings = get_embedding([query])
    if embeddings and len(embeddings) > 0:
        return embeddings[0]
    return None


def embed_documents(documents: List[str]) -> Optional[List[List[float]]]:
    """Generate embeddings for a list of document chunks.

    Args:
        documents: List of document text strings.

    Returns:
        List of embedding vectors, one per document.
    """
    return get_embedding(documents)