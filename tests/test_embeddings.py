"""Unit tests for YouTube Video RAG Chatbot embedding module."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.embeddings.embedder import (
    get_embedding_model_name,
    get_base_url,
    OllamaEmbeddingError,
    OllamaConnectionError,
    get_embedding,
    embed_query,
    embed_documents,
)


def test_get_embedding_model_name():
    """Test that the embedding model name is configured correctly."""
    model_name = get_embedding_model_name()
    assert model_name == "nomic-embed-text"


def test_get_base_url():
    """Test that the base URL is configured correctly."""
    base_url = get_base_url()
    assert base_url == "http://localhost:11434"


def test_ollama_embedding_error():
    """Test that OllamaEmbeddingError is a proper exception."""
    try:
        raise OllamaEmbeddingError("test error")
    except OllamaEmbeddingError as e:
        assert str(e) == "test error"


def test_ollama_connection_error():
    """Test that OllamaConnectionError is a proper exception."""
    try:
        raise OllamaConnectionError("connection error")
    except OllamaConnectionError as e:
        assert str(e) == "connection error"


def test_get_embedding_with_mock(monkeypatch):
    """Test embedding generation with mocked Ollama /api/embed response."""
    import requests

    captured = {}

    class FakeResponse:
        status_code = 200
        text = ""

        def json(self):
            return {"embeddings": [[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]}

    def fake_post(url, json=None, timeout=None):
        captured["url"] = url
        captured["json"] = json
        return FakeResponse()

    monkeypatch.setattr(requests, "post", fake_post)

    vectors = get_embedding(["hello", "world"])
    assert captured["url"].endswith("/api/embed")
    assert captured["json"] == {"model": "nomic-embed-text", "input": ["hello", "world"]}
    assert vectors == [[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]


def test_get_embedding_legacy_fallback(monkeypatch):
    """Test fallback to /api/embeddings with 'prompt' when /api/embed returns 404."""
    import requests

    calls = []

    class FakeResp:
        def __init__(self, status_code, data):
            self.status_code = status_code
            self._data = data
            self.text = str(data)

        def json(self):
            return self._data

    def fake_post(url, json=None, timeout=None):
        calls.append((url, json))
        if url.endswith("/api/embed"):
            return FakeResp(404, {"error": "not found"})
        return FakeResp(200, {"embedding": [0.7, 0.8]})

    monkeypatch.setattr(requests, "post", fake_post)

    vec = embed_query("test query")
    assert vec == [0.7, 0.8]
    assert calls[1][0].endswith("/api/embeddings")
    assert calls[1][1] == {"model": "nomic-embed-text", "prompt": "test query"}


def test_get_embedding_connection_error(monkeypatch):
    """Test connection error raises OllamaConnectionError."""
    import pytest
    import requests

    def fake_post(*args, **kwargs):
        raise requests.ConnectionError("refused")

    monkeypatch.setattr(requests, "post", fake_post)

    with pytest.raises(OllamaConnectionError):
        get_embedding(["hello"])


def test_embedding_documents_function():
    """Test embed_documents function is callable."""
    from app.embeddings.embedder import embed_documents
    assert callable(embed_documents)


if __name__ == "__main__":
    test_get_embedding_model_name()
    test_get_base_url()
    test_ollama_embedding_error()
    test_ollama_connection_error()
    test_embedding_documents_function()
    print("All embedding tests passed!")