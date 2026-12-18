"""Unit tests for ChromaDB query handling, RAG retriever, and RAG chain."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.rag import chain, retriever
from app.vectorstore import chroma_db


class _FakeCollection:
    def __init__(self, count_val=2, existing_ids=None):
        self._count = count_val
        self._existing_ids = existing_ids or []
        self.upsert_calls = []
        self.delete_calls = []
        self.query_calls = []

    def count(self):
        return self._count

    def upsert(self, **kwargs):
        self.upsert_calls.append(kwargs)

    def get(self, **kwargs):
        return {"ids": self._existing_ids}

    def delete(self, **kwargs):
        self.delete_calls.append(kwargs)

    def query(self, **kwargs):
        self.query_calls.append(kwargs)
        return {
            "ids": [["vid1_000000", "vid1_000001"]],
            "documents": [["First chunk text", "Second chunk text"]],
            "metadatas": [[
                {"video_id": "vid1", "start": 0.0, "end": 12.0},
                {"video_id": "vid1", "start": 12.0, "end": 25.0},
            ]],
            "distances": [[0.18, 0.35]],
        }


def test_search_chunks_uses_query_embeddings_and_returns_all_results(monkeypatch):
    fake_col = _FakeCollection(count_val=5)
    monkeypatch.setattr(chroma_db, "get_vector_store", lambda: fake_col)

    results = chroma_db.search_chunks(
        query="What is discussed?",
        video_id="vid1",
        top_k=4,
        query_embedding=[0.1, 0.2, 0.3],
    )

    assert len(results) == 2
    assert results[0]["id"] == "vid1_000000"
    assert results[1]["id"] == "vid1_000001"
    assert results[1]["text"] == "Second chunk text"
    assert fake_col.query_calls[0]["query_embeddings"] == [[0.1, 0.2, 0.3]]
    assert "query_texts" not in fake_col.query_calls[0]
    assert fake_col.query_calls[0]["where"] == {"video_id": "vid1"}


def test_add_chunks_prunes_stale_ids(monkeypatch):
    fake_col = _FakeCollection(existing_ids=["vid1_000000", "vid1_000001", "vid1_000002"])
    monkeypatch.setattr(chroma_db, "get_vector_store", lambda: fake_col)

    indexed = chroma_db.add_chunks([
        {
            "id": "vid1_000000",
            "embedding": [0.1, 0.2],
            "text": "Chunk 0",
            "video_id": "vid1",
            "start": 0.0,
            "end": 10.0,
        },
        {
            "id": "vid1_000001",
            "embedding": [0.3, 0.4],
            "text": "Chunk 1",
            "video_id": "vid1",
            "start": 10.0,
            "end": 20.0,
        },
    ])

    assert indexed == 2
    assert fake_col.delete_calls == [{"ids": ["vid1_000002"]}]


def test_retrieve_passes_query_embedding_and_filters_irrelevant(monkeypatch):
    captured = {}

    monkeypatch.setattr(retriever, "embed_query", lambda q: [0.5, 0.5])

    def fake_search(query=None, video_id="", top_k=4, query_embedding=None):
        captured["query_embedding"] = query_embedding
        return [
            {"id": "c1", "text": "Relevant", "metadata": {"start": 5.0, "end": 10.0}, "distance": 0.25},
            {"id": "c2", "text": "Noise", "metadata": {"start": 50.0, "end": 60.0}, "distance": 1.65},
        ]

    monkeypatch.setattr(retriever, "search_chunks", fake_search)

    chunks, ok = retriever.retrieve("Explain topic", video_id="vid1", top_k=4)
    assert captured["query_embedding"] == [0.5, 0.5]
    assert ok is True
    assert len(chunks) == 1
    assert chunks[0]["id"] == "c1"


def test_retrieve_insufficient_context_when_all_distances_high(monkeypatch):
    monkeypatch.setattr(retriever, "embed_query", lambda q: [0.5, 0.5])
    monkeypatch.setattr(
        retriever,
        "search_chunks",
        lambda **kwargs: [
            {"id": "c1", "text": "Unrelated", "metadata": {"start": 0.0, "end": 5.0}, "distance": 1.5}
        ],
    )

    chunks, ok = retriever.retrieve("Unrelated question", video_id="vid1")
    assert ok is False


def test_build_grounded_prompt_keeps_full_text_and_clean_timestamps():
    long_text = "A" * 700
    prompt = chain.build_grounded_prompt(
        "What happened?",
        [
            {"text": long_text, "metadata": {"start": 0.0, "end": 65.0}},
            {"text": "Point timestamp", "metadata": {"start": 70.0, "end": 70.0}},
        ],
    )
    assert long_text in prompt
    assert "[00:00-01:05]" in prompt
    assert "[01:10]" in prompt
    assert "[01:10-]" not in prompt


def test_generate_answer_includes_zero_start_source(monkeypatch):
    monkeypatch.setattr(
        chain,
        "retrieve",
        lambda question, video_id, top_k=None: (
            [{"text": "Opening statement.", "metadata": {"start": 0.0, "end": 0.0}}],
            True,
        ),
    )
    monkeypatch.setattr(chain, "_invoke_llm", lambda prompt: "The speaker opens with a statement [00:00].")

    result = chain.generate_answer("How does it start?", "vid1")
    assert result["insufficient_context"] is False
    assert "Opening statement." in result["sources"][0]["text"]
    assert result["sources"][0]["start"] == 0.0


def test_invoke_llm_disables_thinking_and_handles_400_fallback(monkeypatch):
    import requests

    calls = []

    class FakeResp:
        def __init__(self, status_code, data, text=""):
            self.status_code = status_code
            self._data = data
            self.text = text

        def json(self):
            return self._data

    def fake_post(url, json=None, timeout=None):
        calls.append(dict(json))
        if "think" in json:
            return FakeResp(400, {}, text='unknown field "think"')
        return FakeResp(200, {"message": {"content": "Answer text"}})

    monkeypatch.setattr(requests, "post", fake_post)

    ans = chain._invoke_llm("Test prompt")
    assert ans == "Answer text"
    assert calls[0]["think"] is False
    assert "think" not in calls[1]
