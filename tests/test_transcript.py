"""Unit tests for YouTube Video RAG Chatbot transcript module."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.ingestion.transcript import extract_video_id, is_valid_youtube_url, fetch_transcript


def test_extract_video_id_watch_url():
    """Test video ID extraction from standard watch, shorts, embed, and youtu.be URLs."""
    # Classic watch URL
    assert extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    # With parameters before and after
    assert extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10s") == "dQw4w9WgXcQ"
    assert extract_video_id("https://www.youtube.com/watch?app=desktop&v=dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    # Short URL
    assert extract_video_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    # Shorts and embed URLs
    assert extract_video_id("https://www.youtube.com/shorts/dQw4w9WgXcQ") == "dQw4w9WgXcQ"
    assert extract_video_id("https://www.youtube.com/embed/dQw4w9WgXcQ") == "dQw4w9WgXcQ"


def test_extract_video_id_invalid():
    """Test that invalid and non-YouTube URLs return None."""
    assert extract_video_id("not a url") is None
    assert extract_video_id("") is None
    assert extract_video_id(None) is None
    assert extract_video_id("https://evil.com/youtube.com/watch?v=dQw4w9WgXcQ") is None
    assert extract_video_id("https://www.youtube.com/watch?v=short") is None


def test_fetch_transcript_uses_v1_api(monkeypatch):
    """Test fetch_transcript uses YouTubeTranscriptApi().fetch() and normalizes snippets."""
    from types import SimpleNamespace
    import youtube_transcript_api

    class FakeFetchedTranscript:
        def to_raw_data(self):
            return [
                {"text": " Hello \n world ", "start": 1.5, "duration": 3.0},
                {"text": "   ", "start": 4.5, "duration": 1.0},
                {"text": "Second   line", "start": 5.5, "duration": 2.5},
            ]

    calls = {}

    class FakeApi:
        def fetch(self, video_id, languages=None):
            calls["video_id"] = video_id
            calls["languages"] = languages
            return FakeFetchedTranscript()

    monkeypatch.setattr(youtube_transcript_api, "YouTubeTranscriptApi", FakeApi)

    entries = fetch_transcript("dQw4w9WgXcQ")
    assert calls["video_id"] == "dQw4w9WgXcQ"
    assert calls["languages"] == ["en"]
    assert entries == [
        {"text": "Hello world", "start": 1.5, "duration": 3.0},
        {"text": "Second line", "start": 5.5, "duration": 2.5},
    ]

    # Also verify snippet object attributes work even without to_raw_data
    class FakeApiObjects:
        def fetch(self, video_id, languages=None):
            return [SimpleNamespace(text="Obj\ntext", start=10.0, duration=4.0)]

    monkeypatch.setattr(youtube_transcript_api, "YouTubeTranscriptApi", FakeApiObjects)
    assert fetch_transcript("dQw4w9WgXcQ", languages=["fr"]) == [
        {"text": "Obj text", "start": 10.0, "duration": 4.0},
    ]


def test_is_valid_youtube_url():
    """Test URL validation."""
    assert is_valid_youtube_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ") is True
    assert is_valid_youtube_url("https://youtu.be/dQw4w9WgXcQ") is True
    assert is_valid_youtube_url("https://www.google.com") is False
    assert is_valid_youtube_url("") is False


def test_fetch_transcript_invalid_video():
    """Test fetch_transcript handles invalid video IDs gracefully."""
    # This should not crash even for invalid video IDs
    result = fetch_transcript("invalid_video_id_12345")
    # Should return None for invalid video, not crash
    assert result is None


if __name__ == "__main__":
    test_extract_video_id_watch_url()
    test_extract_video_id_invalid()
    test_is_valid_youtube_url()
    test_fetch_transcript_invalid_video()
    print("All transcript tests passed!")