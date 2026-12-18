"""Transcript extraction and URL validation for YouTube Video RAG Chatbot."""

import logging
import os
import re
from typing import Dict, List, Optional
from urllib.parse import parse_qs, urlparse

logger = logging.getLogger(__name__)

_VIDEO_ID_RE = re.compile(r"^[a-zA-Z0-9_-]{11}$")
_YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
}
_YOUTU_BE_HOSTS = {
    "youtu.be",
    "www.youtu.be",
}


def extract_video_id(url: str) -> Optional[str]:
    """Validate a supported YouTube URL and return its video ID.

    Supports:
    - https://www.youtube.com/watch?v=VIDEO_ID (including extra query params)
    - https://www.youtube.com/shorts/VIDEO_ID
    - https://www.youtube.com/embed/VIDEO_ID
    - https://www.youtube.com/live/VIDEO_ID
    - https://youtu.be/VIDEO_ID

    Args:
        url: YouTube video URL to validate and extract ID from.

    Returns:
        Video ID string if URL is valid, None otherwise.
    """
    if not url or not isinstance(url, str) or not url.strip():
        return None

    cleaned = url.strip()
    parsed = urlparse(cleaned)
    host = (parsed.hostname or "").lower()
    path_parts = [part for part in parsed.path.split("/") if part]

    video_id: Optional[str] = None

    if host in _YOUTU_BE_HOSTS:
        if path_parts:
            video_id = path_parts[0]
    elif host in _YOUTUBE_HOSTS:
        if parsed.path == "/watch":
            v_params = parse_qs(parsed.query).get("v", [])
            if v_params:
                video_id = v_params[0]
        elif len(path_parts) >= 2 and path_parts[0] in {"shorts", "embed", "live", "v"}:
            video_id = path_parts[1]

    if video_id and _VIDEO_ID_RE.match(video_id):
        return video_id

    return None


def is_valid_youtube_url(url: str) -> bool:
    """Check if a URL is a supported YouTube URL format.

    Args:
        url: URL to validate.

    Returns:
        True if the URL matches a supported YouTube format.
    """
    return extract_video_id(url) is not None


def normalize_text(text: str) -> str:
    """Normalize transcript text while preserving meaning.

    Handles:
    - Leading/trailing whitespace
    - Multiple consecutive spaces -> single space
    - Normalizes line breaks to spaces
    - Preserves meaningful punctuation and sentence boundaries
    - Keeps technical terms and important words intact

    Args:
        text: Raw transcript text entry.

    Returns:
        Normalized text string.
    """
    if not text:
        return ""

    text = text.strip()
    text = re.sub(r"[\r\n]+", " ", text)
    text = re.sub(r" {2,}", " ", text)
    return text.strip()


def _get_default_languages() -> List[str]:
    """Return preferred transcript languages from configuration."""
    raw = os.getenv("TRANSCRIPT_LANGUAGES", "en")
    langs = [lang.strip() for lang in raw.split(",") if lang.strip()]
    return langs or ["en"]


def fetch_transcript(
    video_id: str,
    languages: List[str] | None = None,
) -> Optional[List[Dict]]:
    """Fetch transcript entries for a YouTube video.

    Args:
        video_id: YouTube video ID.
        languages: Preferred language codes (e.g., ["en", "fr"]).

    Returns:
        List of transcript entries with text, start time, and duration,
        or None if transcript cannot be retrieved.
    """
    if not video_id or not _VIDEO_ID_RE.match(video_id):
        logger.warning("Invalid YouTube video ID provided to fetch_transcript: %r", video_id)
        return None

    from youtube_transcript_api import YouTubeTranscriptApi
    from youtube_transcript_api._errors import (
        NoTranscriptFound,
        TranscriptsDisabled,
        VideoUnavailable,
        YouTubeTranscriptApiException,
    )

    preferred_languages = languages if languages is not None else _get_default_languages()
    api = YouTubeTranscriptApi()

    try:
        try:
            fetched = api.fetch(video_id, languages=preferred_languages)
        except NoTranscriptFound:
            if languages is not None:
                raise
            # Fall back to any available transcript when no explicit language was forced
            transcript_list = api.list(video_id)
            fallback = next(iter(transcript_list), None)
            if fallback is None:
                return None
            fetched = fallback.fetch()

        raw_entries = fetched.to_raw_data() if hasattr(fetched, "to_raw_data") else fetched

        entries: List[Dict] = []
        for entry in raw_entries:
            raw_text = entry["text"] if isinstance(entry, dict) else getattr(entry, "text", "")
            start = entry["start"] if isinstance(entry, dict) else getattr(entry, "start", 0.0)
            duration = entry["duration"] if isinstance(entry, dict) else getattr(entry, "duration", 0.0)

            normalized_text = normalize_text(raw_text)
            if not normalized_text:
                continue

            entries.append({
                "text": normalized_text,
                "start": float(start),
                "duration": float(duration),
            })

        return entries

    except (TranscriptsDisabled, VideoUnavailable, NoTranscriptFound) as e:
        logger.info("Transcript unavailable for video %s: %s", video_id, e)
        return None
    except YouTubeTranscriptApiException as e:
        logger.warning("YouTube transcript API error for video %s: %s", video_id, e)
        return None
    except Exception as e:
        logger.exception("Unexpected error fetching transcript for video %s: %s", video_id, e)
        return None