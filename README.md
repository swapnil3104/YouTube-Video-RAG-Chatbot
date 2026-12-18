# YouTube Video RAG Chatbot

A local Retrieval-Augmented Generation (RAG) chatbot built with Python, Streamlit, Ollama, and ChromaDB. Submit a YouTube video URL to extract and index its transcript locally, then ask natural-language questions answered strictly from the transcript with source timestamps and excerpts.

## Features

- **YouTube URL Validation & Transcript Extraction**: Supports `youtube.com/watch?v=...`, `youtube.com/shorts/...`, `youtube.com/embed/...`, `youtube.com/live/...`, and `youtu.be/...` URLs using `youtube-transcript-api`.
- **Timestamp-Aware Chunking**: Splits normalized transcripts into overlapping chunks while preserving accurate `start` and `end` timestamps per chunk.
- **Local Embeddings & LLM Inference**: Uses Ollama (`nomic-embed-text` for embeddings and a local chat model such as `qwen3.5:4b` or `llama3.1`) with automatic `NO_PROXY` bypass for `localhost` / `127.0.0.1`.
- **Persistent Vector Storage**: Stores embeddings and video-isolated metadata in ChromaDB (`./chroma_db`), with an automatic persistent SQLite + NumPy cosine-similarity fallback if native `chromadb_rust_bindings` DLLs are blocked by OS Application Control policies.
- **Grounded Q&A with Citations**: Filters retrieval by active `video_id`, validates relevance thresholds, cites source timestamps, and refuses to guess when transcript evidence is insufficient.

## Quick Start

1. **Ensure Python 3.11+** is installed.
2. **Install and start Ollama** locally, then pull the required models:
   ```bash
   ollama pull nomic-embed-text
   ollama pull qwen3.5:4b
   ```
3. **Create a virtual environment and install dependencies**:
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` if you want to change models, chunking parameters, or retrieval settings.
5. **Run the Streamlit app**:
   ```bash
   python -m streamlit run app/main.py
   ```
   Open http://localhost:8501 in your browser.

## Run with Docker

Docker runs the Streamlit app and ChromaDB in a Linux container while connecting to your local Ollama service on the host (`host.docker.internal:11434`).

1. **Ensure Ollama is running on your host** (listening on port `11434`, with `nomic-embed-text` and your chat model pulled).
   - Note: On Windows/macOS Docker Desktop, if Ollama only listens on `127.0.0.1`, set `OLLAMA_HOST=0.0.0.0` before starting Ollama so the container can reach `host.docker.internal:11434`.
2. **Build and start the container**:
   ```bash
   docker compose up --build -d
   ```
   Open http://localhost:8501 in your browser. Vector data is persisted in `./chroma_db`.
3. **Optional — run Ollama inside Docker too**:
   ```bash
   DOCKER_OLLAMA_BASE_URL=http://ollama:11434 docker compose --profile ollama up --build -d
   docker exec -it youtube-rag-ollama ollama pull nomic-embed-text
   docker exec -it youtube-rag-ollama ollama pull qwen3.5:4b
   ```
4. **Run tests inside the container**:
   ```bash
   docker compose run --rm app python -m pytest tests/ -v --tb=short
   ```
5. **Stop containers**:
   ```bash
   docker compose down
   ```

## Configuration (`.env`)

| Variable | Default | Description |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Local Ollama server URL |
| `LLM_MODEL` | `qwen3.5:4b` | Ollama chat model for answer generation |
| `EMBEDDING_MODEL` | `nomic-embed-text` | Ollama embedding model |
| `LLM_TIMEOUT` | `180` | Request timeout in seconds for Ollama chat |
| `CHROMA_DB_PATH` | `./chroma_db` | Directory for persistent vector storage |
| `CHROMA_COLLECTION_NAME` | `youtube_transcripts` | Vector store collection name |
| `CHUNK_SIZE` | `800` | Maximum characters per transcript chunk |
| `CHUNK_OVERLAP` | `150` | Character overlap between adjacent chunks |
| `RETRIEVER_TOP_K` | `4` | Number of chunks retrieved per question |
| `RELEVANCE_DISTANCE_THRESHOLD` | `1.0` | Maximum cosine distance for sufficient context |
| `TRANSCRIPT_LANGUAGES` | `en` | Comma-separated preferred transcript language codes |

## Project Structure

```text
YouTube-Video-RAG-Chatbot/
├── app/
│   ├── __init__.py              # Package initialization, .env loading, local proxy bypass
│   ├── main.py                  # Streamlit UI and session management
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── transcript.py        # URL validation and YouTube transcript fetching
│   │   └── text_splitter.py     # Transcript normalization and timestamp-aware chunking
│   ├── embeddings/
│   │   ├── __init__.py
│   │   └── embedder.py          # Ollama embedding service (/api/embed with legacy fallback)
│   ├── vectorstore/
│   │   ├── __init__.py
│   │   └── chroma_db.py         # ChromaDB persistent store + SQLite/NumPy fallback
│   └── rag/
│       ├── __init__.py
│       ├── retriever.py         # Video-isolated similarity search and relevance check
│       └── chain.py             # Grounded prompt construction and Ollama chat invocation
├── tests/
│   ├── test_chromadb.py         # Vector store and SQLite fallback tests
│   ├── test_chunking.py         # Timestamp-aware chunking tests
│   ├── test_embeddings.py       # Embedding service tests
│   ├── test_rag.py              # Retriever, prompt, and LLM chain tests
│   └── test_transcript.py       # URL validation and transcript fetching tests
├── Docs/                        # PRD, architecture, design, rules, and task docs
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Running Tests

Run the unit test suite with `pytest`:

```bash
python -m pytest tests/ -v --tb=short
```
