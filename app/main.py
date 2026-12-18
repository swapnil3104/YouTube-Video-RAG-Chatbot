"""Streamlit application entry point for YouTube Video RAG Chatbot."""

import logging
import os
import sys
from pathlib import Path

logger = logging.getLogger(__name__)

_PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from app.embeddings.embedder import (
    OllamaConnectionError,
    OllamaEmbeddingError,
    embed_documents,
    get_embedding_model_name,
)
from app.ingestion.text_splitter import (
    create_timestamp_aware_chunks,
    format_timestamp,
    normalize_transcript,
)
from app.ingestion.transcript import (
    extract_video_id,
    fetch_transcript,
    is_valid_youtube_url,
)
from app.rag.chain import LLMRetrievalError, generate_answer
from app.vectorstore.chroma_db import (
    ChromaDBConnectionError,
    ChromaDBError,
    add_chunks,
)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "150"))
RETRIEVER_TOP_K = int(os.getenv("RETRIEVER_TOP_K", "4"))

# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="YouTube Video RAG Chatbot",
    page_icon="🎥",
    layout="wide",
)

st.title("YouTube Video RAG Chatbot")
st.caption("Ask questions about the content of a YouTube video with source timestamps")

# ---------------------------------------------------------------------------
# Session state initialization
# ---------------------------------------------------------------------------

if "processing_complete" not in st.session_state:
    st.session_state.processing_complete = False

if "active_video_id" not in st.session_state:
    st.session_state.active_video_id = None

if "video_stats" not in st.session_state:
    st.session_state.video_stats = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "video_url_input" not in st.session_state:
    st.session_state.video_url_input = ""

if "just_processed" not in st.session_state:
    st.session_state.just_processed = False


def _reset_all_state() -> None:
    """Clear active video, chat history, and URL input."""
    st.session_state.processing_complete = False
    st.session_state.active_video_id = None
    st.session_state.video_stats = None
    st.session_state.messages = []
    st.session_state.video_url_input = ""
    st.session_state.just_processed = False


# ---------------------------------------------------------------------------
# URL Input Section
# ---------------------------------------------------------------------------

with st.container(border=True):
    st.header("YouTube Video URL")

    video_url = st.text_input(
        "YouTube video URL",
        key="video_url_input",
        placeholder="Paste a YouTube link here...",
    )
    cleaned_url = video_url.strip()
    url_is_valid = bool(cleaned_url) and is_valid_youtube_url(cleaned_url)

    col1, col2 = st.columns([1, 1])
    with col1:
        process_clicked = st.button(
            "Process Video",
            type="primary",
            disabled=not url_is_valid,
            use_container_width=True,
        )
    with col2:
        if st.session_state.get("active_video_id"):
            st.button(
                "Process Another Video",
                type="secondary",
                use_container_width=True,
                on_click=_reset_all_state,
            )

    if cleaned_url and not url_is_valid:
        st.error("Invalid YouTube URL. Please enter a valid standard watch URL, short URL, or youtu.be link.")

# Video processing workflow
if process_clicked and url_is_valid:
    st.session_state.processing_complete = False
    st.session_state.active_video_id = None
    st.session_state.video_stats = None
    st.session_state.messages = []
    st.session_state.just_processed = False

    video_id = extract_video_id(cleaned_url)
    transcript_entries = None
    fetch_failed = False

    if video_id:
        with st.spinner("Fetching transcript..."):
            try:
                transcript_entries = fetch_transcript(video_id)
            except Exception as e:
                st.error(f"Network/API failure while fetching transcript: {str(e)}")
                fetch_failed = True

    if not fetch_failed:
        if not video_id or transcript_entries is None or len(transcript_entries) == 0:
            st.error("Transcript unavailable for this video. This video may not have captions enabled.")
        else:
            with st.spinner("Creating transcript chunks..."):
                normalized_entries = normalize_transcript(transcript_entries)
                chunks = create_timestamp_aware_chunks(
                    normalized_entries,
                    chunk_size=CHUNK_SIZE,
                    chunk_overlap=CHUNK_OVERLAP,
                    video_id=video_id,
                )

            if not chunks:
                st.error("Transcript contained no usable text to index.")
            else:
                try:
                    embedding_model = get_embedding_model_name()
                    st.info(f"Using embedding model: {embedding_model}")

                    with st.spinner("Generating embeddings and indexing..."):
                        chunk_texts = [chunk["text"] for chunk in chunks]
                        embeddings = embed_documents(chunk_texts)

                        if (
                            not embeddings
                            or len(embeddings) != len(chunks)
                            or any(not vec for vec in embeddings)
                        ):
                            raise OllamaEmbeddingError(
                                "Embedding count did not match transcript chunks."
                            )

                        chunks_with_embeddings = []
                        for i, chunk in enumerate(chunks):
                            chunks_with_embeddings.append({
                                "id": chunk["chunk_id"],
                                "embedding": embeddings[i],
                                "text": chunk["text"],
                                "video_id": chunk["video_id"],
                                "chunk_id": chunk["chunk_id"],
                                "start": chunk["start"],
                                "end": chunk["end"],
                                "chunk_index": chunk["chunk_index"],
                            })

                        indexed_count = add_chunks(chunks_with_embeddings)

                    # Commit active video state only after indexing succeeds, then rerun
                    # so "Process Another Video" renders immediately in the header.
                    st.session_state.active_video_id = video_id
                    st.session_state.video_stats = {
                        "entries": len(transcript_entries),
                        "chunks": indexed_count,
                    }
                    st.session_state.processing_complete = True
                    st.session_state.just_processed = True
                    st.rerun()

                except OllamaConnectionError:
                    st.error("Ollama unavailable. Please ensure Ollama is running and the models are loaded.")
                except OllamaEmbeddingError as e:
                    st.error(f"Embedding failure: {str(e)}")
                except ChromaDBConnectionError:
                    st.error("ChromaDB storage failure. Please check the ChromaDB path and configuration.")
                except ChromaDBError as e:
                    st.error(f"ChromaDB error: {str(e)}")
                except Exception as e:
                    logger.exception("Unexpected error during indexing: %s", e)
                    st.error(f"Unexpected error during indexing: {str(e)}")

# Chat interface
if st.session_state.processing_complete and st.session_state.get("active_video_id"):
    video_id = st.session_state.active_video_id
    stats = st.session_state.get("video_stats") or {}

    if st.session_state.get("just_processed"):
        st.success("Video processed successfully! Indexing complete. You can now ask questions.")
        st.session_state.just_processed = False

    st.success(
        f"Active Video ID: `{video_id}` | "
        f"Transcript entries: {stats.get('entries', 'N/A')} | "
        f"Indexed chunks: {stats.get('chunks', 'N/A')}"
    )

    st.divider()

    chat_container = st.container(height=400)
    question = st.chat_input("Ask a question about this video...")

    pending_question: str | None = None
    if question is not None:
        if not question.strip():
            with chat_container:
                st.warning("Please enter a question.")
        else:
            pending_question = question.strip()
            st.session_state.messages.append({"role": "user", "content": pending_question, "sources": []})

    with chat_container:
        if st.session_state.messages:
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    if message.get("is_error"):
                        st.error(message["content"])
                    else:
                        st.markdown(message["content"])
                    if message.get("sources"):
                        with st.expander("Source details"):
                            for src in message["sources"]:
                                start_ts = format_timestamp(src.get("start", 0.0))
                                end_ts = format_timestamp(src.get("end", 0.0))
                                src_text = src.get("text", "")
                                st.write(f"Timestamp: {start_ts} - {end_ts}")
                                st.write(f"Excerpt: {src_text[:200]}{'...' if len(src_text) > 200 else ''}")
        else:
            st.caption("No messages yet. Ask a question below!")

        if pending_question is not None:
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        result = generate_answer(
                            question=pending_question,
                            video_id=video_id,
                            top_k=RETRIEVER_TOP_K,
                        )

                        if result.get("insufficient_context", False):
                            answer = result.get(
                                "answer",
                                "I couldn't find enough information in this video's transcript to answer that confidently.",
                            )
                            st.markdown(answer)
                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": answer,
                                "sources": [],
                            })
                        else:
                            answer = result.get("answer", "")
                            sources = result.get("sources", [])

                            st.markdown(answer)

                            if sources:
                                with st.expander("Source details"):
                                    for src in sources:
                                        start_ts = format_timestamp(src.get("start", 0.0))
                                        end_ts = format_timestamp(src.get("end", 0.0))
                                        st.write(f"Timestamp: {start_ts} - {end_ts}")
                                        st.write(f"Excerpt: {src.get('text', '')}")

                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": answer,
                                "sources": sources,
                            })
                    except (OllamaConnectionError, OllamaEmbeddingError, LLMRetrievalError) as e:
                        err_msg = f"Model/retrieval error: {str(e)}"
                        st.error(err_msg)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": err_msg,
                            "sources": [],
                            "is_error": True,
                        })
                    except Exception as e:
                        err_msg = f"Failed to generate answer: {str(e)}"
                        st.error(err_msg)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": err_msg,
                            "sources": [],
                            "is_error": True,
                        })

    # 6.5 Session and video controls
    st.divider()
    col_reset, col_clear = st.columns(2)
    with col_reset:
        if st.button("Reset Conversation", help="Clear chat history but keep video context"):
            st.session_state.messages = []
            st.rerun()

    with col_clear:
        st.button(
            "Clear All",
            help="Reset video processing and chat state",
            on_click=_reset_all_state,
        )

# Help text at the bottom
st.divider()
_llm_model = os.getenv("LLM_MODEL", "llama3.1")
_emb_model = get_embedding_model_name()
st.caption(
    "⚠️ This application processes YouTube transcripts locally using Ollama and local vector storage. "
    f"Ensure Ollama is running with `{_llm_model}` and `{_emb_model}` models before use."
)