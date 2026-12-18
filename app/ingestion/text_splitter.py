"""Timestamp-aware transcript chunking for YouTube Video RAG Chatbot."""

from typing import Dict, List, Optional, Tuple

from app.ingestion.transcript import normalize_text


def format_timestamp(seconds: float) -> str:
    """Convert seconds to MM:SS or HH:MM:SS format.

    Args:
        seconds: Time in seconds.

    Returns:
        Formatted time string.
    """
    if seconds < 0:
        seconds = 0

    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)

    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


class TranscriptEntry:
    """Represents a single transcript entry with timing metadata."""

    def __init__(self, text: str, start: float, duration: float):
        self.text = text
        self.start = float(start)
        self.duration = max(0.0, float(duration))
        self.end = self.start + self.duration


def normalize_transcript(
    entries: List[Dict],
) -> List[TranscriptEntry]:
    """Normalize transcript entries from API format.

    Args:
        entries: List of dicts with 'text', 'start', 'duration' keys.

    Returns:
        List of TranscriptEntry objects with preserved timing.
    """
    normalized = []
    for entry in entries:
        text = normalize_text(entry.get("text", ""))
        if not text:
            continue

        start = float(entry.get("start", 0.0))
        duration = float(entry.get("duration", 0.0))
        if duration < 0:
            duration = 0.0

        normalized.append(TranscriptEntry(text=text, start=start, duration=duration))

    return normalized


def _build_indexed_text(
    entries: List[TranscriptEntry],
) -> Tuple[str, List[Tuple[int, int, TranscriptEntry]]]:
    """Concatenate entries and record each entry's character span."""
    parts: List[str] = []
    spans: List[Tuple[int, int, TranscriptEntry]] = []
    cursor = 0

    for entry in entries:
        text = normalize_text(entry.text)
        if not text:
            continue
        if parts:
            parts.append(" ")
            cursor += 1
        char_start = cursor
        parts.append(text)
        cursor += len(text)
        spans.append((char_start, cursor, entry))

    return "".join(parts), spans


def _compute_chunk_timestamps(
    eff_start: int,
    eff_end: int,
    spans: List[Tuple[int, int, TranscriptEntry]],
) -> Tuple[float, float]:
    """Compute earliest start and latest end timestamp for a character range."""
    overlapping = [
        (c_start, c_end, entry)
        for c_start, c_end, entry in spans
        if c_end > eff_start and c_start < eff_end
    ]

    if not overlapping:
        return spans[0][2].start, spans[-1][2].end

    if len(overlapping) == 1:
        c_start, c_end, entry = overlapping[0]
        if (eff_start > c_start or eff_end < c_end) and entry.duration > 0:
            span_len = max(c_end - c_start, 1)
            rel_start = max(0.0, (eff_start - c_start) / span_len)
            rel_end = min(1.0, (eff_end - c_start) / span_len)
            return (
                entry.start + rel_start * entry.duration,
                entry.start + rel_end * entry.duration,
            )
        return entry.start, entry.end

    chunk_start = overlapping[0][2].start
    chunk_end = max(entry.end for _, _, entry in overlapping)
    return chunk_start, chunk_end


def create_timestamp_aware_chunks(
    entries: List[TranscriptEntry],
    chunk_size: int = 800,
    chunk_overlap: int = 150,
    video_id: str | None = None,
) -> List[Dict]:
    """Create overlapping chunks from transcript entries while preserving timestamps.

    Chunks respect the earliest start and latest end time of included entries.
    Each chunk is associated with the source video ID for metadata tracking.

    Args:
        entries: List of TranscriptEntry objects.
        chunk_size: Maximum character size for each chunk.
        chunk_overlap: Number of characters of overlap between adjacent chunks.
        video_id: Source video ID to associate with all chunks.

    Returns:
        List of chunk dicts with 'chunk_id', 'text', 'video_id', 'start', 'end',
        'chunk_index', and 'overlap_with_prev' metadata.
    """
    if not entries:
        return []

    chunk_size = max(50, min(chunk_size, 2000))
    chunk_overlap = max(0, min(chunk_overlap, chunk_size // 2))

    all_text, spans = _build_indexed_text(entries)
    if not all_text or not spans:
        return []

    chunks: List[Dict] = []
    start = 0
    chunk_index = 0
    prev_char_end = 0
    text_len = len(all_text)

    while start < text_len:
        end = min(start + chunk_size, text_len)
        search_end = end

        if end < text_len:
            search_start = max(start + 1, end - min(100, chunk_size // 2))
            boundary = _find_sentence_boundary(all_text, search_start, end)
            if boundary is not None and boundary > start:
                search_end = boundary + 1
            else:
                # Avoid splitting mid-word when no sentence boundary is nearby
                word_break = _find_word_boundary(all_text, search_start, end)
                if word_break is not None and word_break > start:
                    search_end = word_break

        raw_slice = all_text[start:search_end]
        leading_ws = len(raw_slice) - len(raw_slice.lstrip())
        trailing_ws = len(raw_slice) - len(raw_slice.rstrip())
        eff_start = start + leading_ws
        eff_end = search_end - trailing_ws

        if eff_end > eff_start:
            chunk_text = all_text[eff_start:eff_end]
            chunk_start, chunk_end = _compute_chunk_timestamps(eff_start, eff_end, spans)

            if video_id:
                chunk_id = f"{video_id}_{chunk_index:06d}"
            else:
                chunk_id = f"{spans[0][2].start}_{chunk_index:06d}"

            overlap_with_prev = chunk_index > 0 and eff_start < prev_char_end

            chunks.append({
                "chunk_id": chunk_id,
                "text": chunk_text,
                "video_id": video_id,
                "start": chunk_start,
                "end": chunk_end,
                "chunk_index": chunk_index,
                "overlap_with_prev": overlap_with_prev,
            })

            prev_char_end = eff_end
            chunk_index += 1

        if search_end >= text_len:
            break

        next_start = max(start + 1, search_end - chunk_overlap)
        # Snap overlap start to word boundary if it landed mid-word
        if (
            next_start < search_end
            and next_start > 0
            and all_text[next_start - 1] != " "
            and all_text[next_start] != " "
        ):
            space_idx = all_text.find(" ", next_start, search_end)
            if space_idx != -1 and space_idx + 1 < search_end:
                next_start = space_idx + 1

        start = next_start

        if chunk_index > 10000:
            break

    return chunks


def _find_sentence_boundary(
    text: str, search_start: int, search_end: int
) -> Optional[int]:
    """Find a sentence boundary (., !, ?) near the given range."""
    for i in range(search_end - 1, search_start - 1, -1):
        if i < len(text) and text[i] in ".?!":
            if i + 1 >= len(text) or text[i + 1] in " \n\r":
                return i
    return None


def _find_word_boundary(
    text: str, search_start: int, search_end: int
) -> Optional[int]:
    """Find a whitespace boundary near the end of a range to avoid splitting words."""
    for i in range(search_end - 1, search_start - 1, -1):
        if i < len(text) and text[i] == " ":
            return i
    return None