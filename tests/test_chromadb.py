"""Unit tests for YouTube Video RAG Chatbot ChromaDB module."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.vectorstore.chroma_db import (
    get_vector_store,
    add_chunks,
    search_chunks,
    get_collection_info,
    ChromaDBError,
    ChromaDBConnectionError,
)


def test_chroma_db_imports():
    """Test that ChromaDB module imports work correctly."""
    assert callable(get_vector_store)
    assert callable(add_chunks)
    assert callable(search_chunks)
    assert callable(get_collection_info)


def test_chroma_db_error_classes():
    """Test that error classes are proper exceptions."""
    try:
        raise ChromaDBError("chroma error")
    except ChromaDBError:
        pass
    
    try:
        raise ChromaDBConnectionError("connection error")
    except ChromaDBConnectionError:
        pass


def test_collection_info_structure():
    """Test that get_collection_info returns expected structure."""
    info = get_collection_info()
    # Should return a dict with at least name and path
    assert isinstance(info, dict)
    assert "name" in info or "path" in info


def test_sqlite_fallback_persistence_and_video_isolation(tmp_path, monkeypatch):
    """Test persistent SQLite + NumPy fallback handles upsert, cosine search, and isolation."""
    import chromadb
    from app.vectorstore import chroma_db

    monkeypatch.setenv("CHROMA_DB_PATH", str(tmp_path))
    monkeypatch.setenv("CHROMA_COLLECTION_NAME", "test_col")

    def blocked_client(*args, **kwargs):
        raise ImportError("DLL load failed while importing chromadb_rust_bindings: An Application Control policy has blocked this file.")

    monkeypatch.setattr(chromadb, "PersistentClient", blocked_client)

    indexed = add_chunks([
        {
            "id": "vidA_000000",
            "embedding": [1.0, 0.0, 0.0],
            "text": "Video A first topic about embeddings",
            "video_id": "vidA",
            "start": 0.0,
            "end": 10.0,
        },
        {
            "id": "vidA_000001",
            "embedding": [0.0, 1.0, 0.0],
            "text": "Video A second topic about databases",
            "video_id": "vidA",
            "start": 10.0,
            "end": 20.0,
        },
        {
            "id": "vidB_000000",
            "embedding": [1.0, 0.0, 0.0],
            "text": "Video B unrelated video",
            "video_id": "vidB",
            "start": 0.0,
            "end": 8.0,
        },
    ])
    assert indexed == 3

    info = get_collection_info()
    assert info["document_count"] == 3
    assert "error" not in info

    results = search_chunks(
        query="embeddings",
        video_id="vidA",
        top_k=2,
        query_embedding=[0.95, 0.05, 0.0],
    )
    assert len(results) == 2
    assert results[0]["id"] == "vidA_000000"
    assert all(r["metadata"]["video_id"] == "vidA" for r in results)

    # Re-index vidA with 1 chunk and verify stale chunk vidA_000001 is pruned
    add_chunks([
        {
            "id": "vidA_000000",
            "embedding": [1.0, 0.0, 0.0],
            "text": "Video A updated single chunk",
            "video_id": "vidA",
            "start": 0.0,
            "end": 15.0,
        },
    ])
    results_after = search_chunks(query="embeddings", video_id="vidA", top_k=4, query_embedding=[1.0, 0.0, 0.0])
    assert len(results_after) == 1
    assert results_after[0]["text"] == "Video A updated single chunk"
    assert chroma_db.get_collection_info()["document_count"] == 2


if __name__ == "__main__":
    test_chroma_db_imports()
    test_chroma_db_error_classes()
    test_collection_info_structure()
    print("All ChromaDB tests passed!")