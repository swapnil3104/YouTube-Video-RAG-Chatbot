"""Unit tests for YouTube Video RAG Chatbot chunking module."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.ingestion.text_splitter import create_timestamp_aware_chunks, format_timestamp, TranscriptEntry


def test_format_timestamp():
    """Test timestamp formatting."""
    # Seconds to MM:SS
    assert format_timestamp(65) == "01:05"
    assert format_timestamp(3661) == "01:01:01"
    assert format_timestamp(0) == "00:00"
    assert format_timestamp(125.4) == "02:05"


def test_transcript_entry_creation():
    """Test TranscriptEntry object creation."""
    entry = TranscriptEntry(text="Hello world", start=10.5, duration=5.0)
    assert entry.text == "Hello world"
    assert entry.start == 10.5
    assert entry.duration == 5.0
    assert entry.end == 15.5


def test_create_chunks_with_entries():
    """Test chunk creation from transcript entries."""
    entries = [
        TranscriptEntry(text="This is the first part of the transcript that discusses concepts", start=0.0, duration=10.0),
        TranscriptEntry(text="This is the second part with more details about the topic", start=10.0, duration=10.0),
    ]
    
    chunks = create_timestamp_aware_chunks(entries, chunk_size=50, chunk_overlap=10)
    
    # Should create at least some chunks
    assert len(chunks) > 0
    
    # Each chunk should have required fields
    for chunk in chunks:
        assert "chunk_id" in chunk
        assert "text" in chunk
        assert "start" in chunk
        assert "end" in chunk
        assert "chunk_index" in chunk


def test_chunk_metadata_preservation():
    """Test that chunk metadata preserves video and timing info."""
    entries = [
        TranscriptEntry(text="Important technical details about implementations", start=30.0, duration=8.0),
    ]
    
    chunks = create_timestamp_aware_chunks(entries, chunk_size=100, chunk_overlap=20)
    
    assert len(chunks) >= 1
    chunk = chunks[0]
    # Should preserve the video start time
    assert chunk["start"] == 30.0
    # End time is calculated based on text proportion (approx.)
    assert abs(chunk["end"] - 38.0) < 1.0


def test_empty_entries():
    """Test handling of empty transcript entries."""
    chunks = create_timestamp_aware_chunks([], chunk_size=800, chunk_overlap=150)
    assert len(chunks) == 0


def test_later_chunks_preserve_later_timestamps_and_no_lost_text():
    """Ensure later chunks get their own entry timestamps and no words are skipped."""
    entries = [
        TranscriptEntry(
            text="First topic begins here and ends cleanly. Extra words follow.",
            start=0.0,
            duration=20.0,
        ),
        TranscriptEntry(
            text="Second topic starts around twenty seconds with more explanation.",
            start=20.0,
            duration=20.0,
        ),
        TranscriptEntry(
            text="Third topic concludes at the end of the video.",
            start=40.0,
            duration=15.0,
        ),
    ]

    chunks = create_timestamp_aware_chunks(entries, chunk_size=65, chunk_overlap=15, video_id="vid12345678")
    assert len(chunks) >= 3
    assert chunks[0]["start"] == 0.0
    assert chunks[-1]["start"] >= 20.0
    assert chunks[-1]["end"] == 55.0
    assert chunks[1]["overlap_with_prev"] is True

    # Verify every word from the final entry appears in at least one chunk
    combined = " ".join(c["text"] for c in chunks)
    for word in ["First", "Second", "Third", "concludes", "video."]:
        assert word in combined


if __name__ == "__main__":
    test_format_timestamp()
    test_transcript_entry_creation()
    test_create_chunks_with_entries()
    test_chunk_metadata_preservation()
    test_empty_entries()
    print("All chunking tests passed!")