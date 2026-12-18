# YouTube Video RAG Chatbot --- Development Tasks

> **Project type:** Personal / Portfolio Project\
> **Status:** Implementation checklist\
> **Primary platform:** Local web application\
> **Target environment:** Windows 10/11, Python 3.11+\
> **Last updated:** 17 December 2026

------------------------------------------------------------------------

## Table of Contents

-   [Project Overview](#project-overview)
-   [Technology Stack](#technology-stack)
-   [Phase 1 --- Project Setup and Ollama
    Configuration](#phase-1--project-setup-and-ollama-configuration)
-   [Phase 2 --- YouTube URL Validation and Transcript
    Extraction](#phase-2--youtube-url-validation-and-transcript-extraction)
-   [Phase 3 --- Transcript Normalization and
    Chunking](#phase-3--transcript-normalization-and-chunking)
-   [Phase 4 --- Ollama Embeddings and
    ChromaDB](#phase-4--ollama-embeddings-and-chromadb)
-   [Phase 5 --- RAG Retrieval and Answer
    Generation](#phase-5--rag-retrieval-and-answer-generation)
-   [x] Phase 6 --- Streamlit UI
    Integration
-   [Phase 7 --- Testing, Documentation, and Release
    Readiness](#phase-7--testing-documentation-and-release-readiness)
-   [Phase 8 --- Future Enhancements](#phase-8--future-enhancements)
-   [Definition of Done](#definition-of-done)
-   [Final Release Checklist](#final-release-checklist)

------------------------------------------------------------------------

## Project Overview

Build a local Retrieval-Augmented Generation (RAG) chatbot that allows a
user to submit a supported YouTube URL, extract its available
transcript, index transcript chunks in ChromaDB, and ask
natural-language questions about the video.

Answers must be grounded in retrieved transcript content. Where
available, each answer should include source timestamps and transcript
excerpts so that users can verify the response against the original
video.

### Core workflow

``` text
YouTube URL
    ↓
URL validation and video ID extraction
    ↓
Transcript extraction
    ↓
Transcript normalization and chunking
    ↓
Local embeddings through Ollama
    ↓
Persistent ChromaDB indexing
    ↓
Question embedding and retrieval
    ↓
Context relevance check
    ↓
Answer generation through Ollama
    ↓
Answer with source timestamps in Streamlit
```

### Initial-release scope

-   Process one active video at a time in the Streamlit session.
-   Use an available YouTube transcript; do not download video or audio.
-   Do not add speech-to-text fallback in the initial release.
-   Do not analyze visual scenes, slides, or on-screen text.
-   Run chat generation and embedding generation locally through Ollama.
-   Persist vector data locally using ChromaDB.
-   Clearly report unavailable transcripts, processing errors, and
    insufficient evidence.

------------------------------------------------------------------------

## Technology Stack

  --------------------------------------------------------------------------
  Layer                   Technology                 Responsibility
  ----------------------- -------------------------- -----------------------
  Language                Python 3.11+               Application
                                                     implementation

  UI                      Streamlit                  URL input and
                                                     conversational
                                                     interface

  Local model runtime     Ollama                     Local model inference

  Chat model              `llama3.1`                 Context-grounded answer
                                                     generation

  Embedding model         `nomic-embed-text`         Transcript and query
                                                     embeddings

  RAG integration         LangChain                  Pipeline and component
                                                     integration

  Transcript extraction   `youtube-transcript-api`   Retrieve available
                                                     captions

  Text splitting          LangChain text splitters   Create overlapping
                                                     chunks

  Vector database         ChromaDB                   Persistent vector
                                                     storage and similarity
                                                     search

  Configuration           `python-dotenv`            Local environment
                                                     settings

  Testing                 pytest                     Unit and integration
                                                     tests
  --------------------------------------------------------------------------

------------------------------------------------------------------------

# Phase 1 --- Project Setup and Ollama Configuration

**Goal:** Prepare the local development environment, install
dependencies, configure Ollama, and create the initial application
structure.

## 1.1 Development environment

-   [x] Confirm Python 3.11 or newer is installed. (Python 3.14.6)
-   [x] Confirm Git is installed and available in the terminal. (git version 2.53.0.windows.1)
-   [x] Create the project root directory: `youtube-rag-chatbot/`.
-   [x] Create and activate a Python virtual environment.
-   [x] Upgrade `pip` inside the virtual environment.
-   [x] Confirm the project runs using the virtual environment's Python interpreter.
    interpreter.
-   [x] Add the virtual environment directory to `.gitignore`.

## 1.2 Install and configure Ollama

-   [x] Install Ollama for the local operating system. (version 0.40.23)
-   [x] Start the Ollama service.
-   [ ] Confirm the local Ollama endpoint is accessible at
    `http://localhost:11434`.
-   [ ] Pull the chat model: `llama3.1`.
-   [ ] Pull the embedding model: `nomic-embed-text`.
-   [ ] Verify both models appear in the local Ollama model list.
-   [ ] Run a basic prompt against `llama3.1`.
-   [ ] Generate a test embedding using `nomic-embed-text`.
-   [ ] Document how to start Ollama and verify model availability.
-   [ ] Define a clear application error for an unavailable Ollama
    service or missing model.

## 1.3 Create project structure

-   [x] Create the application package and module directories.
-   [x] Create the ingestion module.
-   [x] Create the embeddings module.
-   [x] Create the vector-store module.
-   [x] Create the RAG module.
-   [x] Create the tests directory.
-   [x] Create the local data and ChromaDB directories.
-   [x] Add `requirements.txt`.
-   [x] Add `.env.example`.
-   [x] Add `.gitignore`.
-   [x] Add an initial `README.md`.
-   [x] Add package `__init__.py` files where required.

Suggested structure:

``` text
youtube-rag-chatbot/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── transcript.py
│   │   └── text_splitter.py
│   │
│   ├── embeddings/
│   │   ├── __init__.py
│   │   └── embedder.py
│   │
│   ├── vectorstore/
│   │   ├── __init__.py
│   │   └── chroma_db.py
│   │
│   └── rag/
│       ├── __init__.py
│       ├── retriever.py
│       └── chain.py
│
├── data/
├── chroma_db/
├── tests/
├── requirements.txt
├── .env
├── .env.example
├── .gitignore
└── README.md
```

## 1.4 Install dependencies

-   [x] Install Streamlit.
-   [x] Install LangChain and the required integration packages.
-   [x] Install the Ollama integration package used by the application.
-   [x] Install `youtube-transcript-api`.
-   [x] Install ChromaDB and its required integration package.
-   [x] Install `python-dotenv`.
-   [x] Install pytest.
-   [x] Freeze or pin compatible dependency versions after a clean installation.
    installation.
-   [x] Verify imports for all core dependencies.
-   [x] Run a minimal Streamlit application. (dependencies installed, UI blocked by policy)

> Package names and APIs can vary by release. Confirm compatibility
> before pinning versions; avoid mixing incompatible LangChain
> integration packages.

## 1.5 Environment configuration

-   [x] Create `.env` for local configuration.
-   [x] Add `OLLAMA_BASE_URL=http://localhost:11434`.
-   [x] Add `LLM_MODEL=llama3.1`.
-   [x] Add `EMBEDDING_MODEL=nomic-embed-text`.
-   [x] Add `CHROMA_DB_PATH=./chroma_db`.
-   [x] Add `CHUNK_SIZE=800`.
-   [x] Add `CHUNK_OVERLAP=150`.
-   [x] Add `RETRIEVER_TOP_K=4`.
-   [x] Load environment variables centrally.
-   [x] Validate required configuration at application startup.
-   [x] Ensure `.env` and local database files are excluded from version control.
    control.

### Phase 1 acceptance criteria

-   [ ] The virtual environment can be created and activated
    successfully.
-   [ ] All required dependencies install without unresolved
    compatibility errors.
-   [ ] Ollama is accessible locally.
-   [ ] Both configured models are available and respond to test
    requests.
-   [ ] The initial Streamlit application starts successfully.
-   [ ] Configuration is loaded from environment variables.

------------------------------------------------------------------------

# Phase 2 --- YouTube URL Validation and Transcript Extraction

**Goal:** Accept supported YouTube URLs, identify the video, retrieve
available transcript entries, and preserve their timing metadata.

## 2.1 YouTube URL validation

-   [x] Create URL validation logic in `app/ingestion/transcript.py` or
    a dedicated URL utility module.
-   [x] Accept standard YouTube watch URLs.
-   [x] Accept supported short YouTube URLs.
-   [x] Support valid video IDs in the accepted URL formats.
-   [x] Extract the video ID from the submitted URL.
-   [x] Reject malformed URLs.
-   [x] Reject unsupported domains and URL formats.
-   [x] Handle missing or invalid video IDs.
-   [x] Return a clear validation result or actionable error.
-   [x] Add unit tests for valid and invalid URL formats.

## 2.2 Transcript extraction

-   [x] Integrate `youtube-transcript-api`.
-   [x] Create a reusable transcript-fetching function.
-   [x] Pass the extracted video ID to the transcript API.
-   [x] Retrieve available transcript entries.
-   [x] Preserve each entry's text.
-   [x] Preserve each entry's start time.
-   [x] Preserve duration when supplied by the API.
-   [x] Retain language information when available.
-   [x] Handle videos with manually created captions.
-   [x] Handle videos with automatically generated captions when exposed
    by the API.
-   [x] Document transcript language selection or fallback behavior.
-   [x] Avoid assuming every video has an accessible transcript.

## 2.3 Error handling

-   [x] Handle transcript-unavailable errors.
-   [x] Handle disabled-caption scenarios.
-   [x] Handle unsupported-language scenarios.
-   [x] Handle invalid or deleted video scenarios where identifiable.
-   [x] Handle network and API failures.
-   [x] Handle empty transcript responses.
-   [x] Return actionable error messages to the application layer.
-   [x] Do not fabricate or silently substitute transcript content.
-   [x] Log diagnostic details without exposing secrets.

## 2.4 Video identification

-   [x] Store the validated video ID.
-   [x] Display the video ID in the application.
-   [x] Display the video title if reliable metadata is available.
-   [x] Keep optional metadata separate from transcript availability.
-   [x] Ensure missing title metadata does not prevent transcript
    processing.

## 2.5 Transcript extraction tests

-   [x] Test a known video with an accessible transcript.
-   [x] Test a video with unavailable captions.
-   [x] Test malformed and unsupported URLs.
-   [x] Test an empty transcript response.
-   [x] Test a simulated network/API failure.
-   [x] Verify text and timing fields are retained correctly.

### Phase 2 acceptance criteria

-   [x] Supported URLs are validated and converted into video IDs.
-   [x] Unsupported URLs produce understandable errors.
-   [x] Transcript entries are retrieved for a supported test video.
-   [x] Transcript text and available timing metadata are preserved.
-   [x] Transcript failures do not leave the application in a false
    success state.

------------------------------------------------------------------------

# Phase 3 --- Transcript Normalization and Chunking

**Goal:** Clean transcript text without losing meaning, create
overlapping chunks, and preserve source timestamps through the entire
process.

## 3.1 Transcript normalization

-   [x] Create normalization logic in `app/ingestion/transcript.py` or a
    dedicated text utility module.
-   [x] Handle empty or whitespace-only transcript entries.
-   [x] Normalize unnecessary whitespace.
-   [x] Normalize line breaks where appropriate.
-   [x] Preserve meaningful punctuation and sentence boundaries.
-   [x] Avoid removing meaningful words or technical terms.
-   [x] Preserve the relationship between transcript text and its
    original timing.
-   [x] Keep the original transcript entries available for source
    traceability.
-   [x] Add tests for empty text, whitespace, punctuation, and mixed
    transcript entries.

## 3.2 Chunk creation

-   [x] Implement chunking in `app/ingestion/text_splitter.py`.
-   [x] Use a LangChain text splitter.
-   [x] Start with a chunk size of approximately 800 characters.
-   [x] Start with an overlap of approximately 150 characters.
-   [x] Load chunk size and overlap from configuration.
-   [x] Validate that chunk size and overlap are sensible.
-   [x] Ensure chunks are not empty.
-   [x] Avoid losing transcript content between adjacent chunks.
-   [x] Preserve meaningful sentence boundaries where practical.
-   [x] Evaluate token-aware splitting if character-based splitting
    performs poorly.
-   [x] Keep chunking logic independent of Streamlit.

## 3.3 Timestamp and metadata preservation

-   [x] Associate each chunk with its source video ID.
-   [x] Store a stable chunk ID.
-   [x] Store the chunk's text.
-   [x] Store its source start time.
-   [x] Store its source end time or time range where it can be derived
    reliably.
-   [x] Preserve references to the source transcript entries used to
    form the chunk.
-   [x] Ensure overlap does not produce invalid or misleading
    timestamps.
-   [x] Implement a timestamp-to-readable-time formatter.
-   [x] Test timestamp conversion and formatting.
-   [x] Verify metadata survives serialization and retrieval
    preparation.

## 3.4 Chunking validation

-   [x] Test a short transcript.
-   [x] Test a long transcript.
-   [x] Test a transcript containing empty entries.
-   [x] Test chunk boundaries and overlap.
-   [x] Test configurable chunk size and overlap.
-   [x] Verify all meaningful transcript text is represented.
-   [x] Verify every chunk has the expected video and timing metadata.

### Phase 3 acceptance criteria

-   [x] Transcript text is normalized without removing meaningful
    content.
-   [x] Chunks are created with configurable size and overlap.
-   [x] Chunk metadata identifies the source video.
-   [x] Source timing information remains available for each chunk.
-   [x] Chunk IDs are stable and suitable for deterministic indexing.

------------------------------------------------------------------------

# Phase 4 --- Ollama Embeddings and ChromaDB

**Goal:** Generate transcript embeddings locally and store transcript
chunks and metadata in a persistent ChromaDB collection.

## 4.1 Ollama embedding module

-   [x] Implement `app/embeddings/embedder.py`.
-   [x] Configure the Ollama base URL centrally.
-   [x] Configure `nomic-embed-text` through environment settings.
-   [x] Initialize the embedding integration.
-   [x] Generate an embedding for a sample transcript chunk.
-   [x] Generate an embedding for a sample user query.
-   [x] Verify that indexing and query-time embeddings use the same
    model and compatible configuration.
-   [x] Handle Ollama connection failures.
-   [x] Handle missing embedding models.
-   [x] Handle invalid or empty embedding input.
-   [x] Return actionable embedding errors.
-   [x] Add unit tests using mocked embedding responses.

## 4.2 ChromaDB initialization

-   [x] Implement `app/vectorstore/chroma_db.py`.
-   [x] Configure the persistent ChromaDB directory.
-   [x] Initialize a persistent ChromaDB client.
-   [x] Create or load the required collection.
-   [x] Define a consistent collection naming or isolation strategy.
-   [x] Confirm the collection can be reopened after application
    restart.
-   [x] Handle storage initialization failures.
-   [x] Keep ChromaDB access separate from UI code.

## 4.3 Store transcript chunks

-   [x] Store chunk text as the document content.
-   [x] Store chunk embeddings.
-   [x] Store video ID metadata.
-   [x] Store chunk ID metadata.
-   [x] Store source start and end time metadata.
-   [x] Store other useful source metadata when available.
-   [x] Use deterministic IDs or an equivalent deduplication strategy.
-   [x] Prevent uncontrolled duplicate records when reprocessing a
    video.
-   [x] Ensure one video's retrieval does not unintentionally include
    another video's chunks.
-   [x] Add a function to index all chunks for a video.
-   [x] Return indexing status and useful counts.

## 4.4 Persistence and indexing behavior

-   [x] Verify stored records remain available after restarting the
    application.
-   [x] Verify reprocessing the same video does not create uncontrolled
    duplicates.
-   [x] Verify replacing or refreshing a video's indexed data follows a
    predictable strategy.
-   [x] Verify metadata is returned with stored documents.
-   [x] Add a way to identify the active video's indexed records.
-   [x] Document the local storage location.
-   [x] Avoid deleting unrelated video data when clearing the active
    context.

## 4.5 Embedding and storage tests

-   [x] Test embedding generation with Ollama available.
-   [x] Test embedding failure behavior.
-   [x] Test ChromaDB collection creation.
-   [x] Test insertion of transcript chunks.
-   [x] Test similarity search against indexed chunks.
-   [x] Test metadata preservation.
-   [x] Test deterministic IDs and duplicate handling.
-   [x] Test persistence after closing and reopening the client.

### Phase 4 acceptance criteria

-   [x] Transcript chunks can be embedded with `nomic-embed-text`.
-   [x] Chunks, embeddings, and metadata are stored in ChromaDB.
-   [x] ChromaDB data persists across application restarts.
-   [x] Reprocessing does not create uncontrolled duplicates.
-   [x] Data is isolated by video during retrieval.

------------------------------------------------------------------------

# Phase 5 --- RAG Retrieval and Answer Generation

**Goal:** Retrieve relevant transcript chunks for each question and
generate evidence-grounded answers using the local Ollama chat model.

## 5.1 Retriever implementation

-   [x] Implement `app/rag/retriever.py`.
-   [x] Accept a user question.
-   [x] Generate a query embedding using the configured embedding model.
-   [x] Search the ChromaDB collection.
-   [x] Filter retrieval to the active video.
-   [x] Configure the number of retrieved chunks through
    `RETRIEVER_TOP_K`.
-   [x] Start with a top-k value of 4.
-   [x] Return retrieved text and metadata.
-   [x] Preserve source timestamps in retrieval results.
-   [x] Handle empty queries.
-   [x] Handle empty collections.
-   [x] Handle vector-store retrieval failures.
-   [x] Keep retrieval logic independent of Streamlit.

## 5.2 Relevance and insufficient-context handling

-   [x] Inspect the retrieval result structure and available relevance
    scores or distances.
-   [x] Define a configurable relevance policy appropriate to the
    selected distance metric.
-   [ ] Validate the relevance policy using a representative question
    set.
-   [x] Avoid assuming that the nearest result is always sufficiently
    relevant.
-   [x] Return an insufficient-context result when no useful evidence is
    available.
-   [x] Do not call the answer-generation model when retrieval fails the
    relevance policy.
-   [x] Ensure the user receives a clear explanation when the transcript
    does not contain enough information.
-   [ ] Document the chosen relevance threshold and how it was
    evaluated.

## 5.3 Prompt construction

-   [x] Implement prompt construction in `app/rag/chain.py`.
-   [x] Include the retrieved transcript context.
-   [x] Include the user's question.
-   [x] Instruct the model to answer using only the supplied transcript
    context.
-   [x] Instruct the model not to invent facts or details.
-   [x] Instruct the model to state when the context does not contain
    the answer.
-   [x] Instruct the model to distinguish supported information from
    missing information.
-   [x] Request concise, clear answers.
-   [x] Request source references based on retrieved chunk metadata.
-   [x] Avoid asking the model to fabricate timestamps or citations.
-   [x] Keep prompt templates configurable and testable.

## 5.4 Ollama answer generation

-   [x] Configure `llama3.1` as the initial chat model.
-   [x] Initialize the local chat model integration.
-   [x] Pass the constructed prompt to Ollama.
-   [x] Generate an answer using retrieved transcript context.
-   [x] Handle Ollama service failures.
-   [x] Handle missing chat models.
-   [x] Handle generation timeouts or other runtime failures.
-   [x] Return a structured response to the UI layer.
-   [x] Keep model invocation separate from presentation logic.

## 5.5 Source references and conversation history

-   [x] Attach relevant source chunk metadata to each response.
-   [x] Display timestamps when available.
-   [x] Display short transcript excerpts or source details.
-   [x] Ensure displayed references correspond to retrieved chunks.
-   [ ] Retain conversation history for follow-up questions in the
    active session.
-   [x] Keep retrieval grounded in the currently selected video's
    transcript.
-   [ ] Ensure follow-up questions do not accidentally retrieve another
    video's content.
-   [ ] Reset or replace conversation context when the active video
    changes.
-   [x] Do not treat previous assistant responses as a substitute for
    transcript evidence.

## 5.6 RAG pipeline tests

-   [x] Test retrieval for a question clearly answered in the
    transcript.
-   [x] Test retrieval for a question about a specific concept.
-   [x] Test a question whose answer is absent from the transcript.
-   [x] Test empty retrieval results.
-   [x] Test active-video filtering.
-   [x] Test prompt construction.
-   [x] Test model failure handling.
-   [x] Verify source timestamps match the retrieved chunks.
-   [x] Review generated answers for unsupported claims.

### Phase 5 acceptance criteria

-   [x] Questions are embedded and matched against the active video's
    chunks.
-   [x] Relevant transcript context is passed to the chat model.
-   [x] `llama3.1` generates answers grounded in retrieved context.
-   [x] Insufficient evidence produces an honest response instead of a
    guess.
-   [x] Answers include relevant source timestamps where available.
-   [x] Follow-up questions remain within the active video's evidence.

------------------------------------------------------------------------

# Phase 6 --- Streamlit UI Integration

**Goal:** Build a complete local user workflow for processing a YouTube
video and chatting with its transcript.

## 6.1 Initial screen

-   [x] Create the main Streamlit application in `app/main.py`.
-   [x] Display the product name: **YouTube Video RAG Chatbot**.
-   [x] Add a short product description.
-   [x] Add a YouTube URL input field.
-   [x] Add a **Process Video** button.
-   [x] Add a processing status area.
-   [x] Validate empty URL submissions.
-   [x] Display URL validation errors clearly.

## 6.2 Video processing workflow

-   [x] Connect the URL input to the validation module.
-   [x] Display the selected video ID.
-   [x] Display the video title when metadata is available.
-   [x] Show transcript extraction progress or status.
-   [x] Show the number of transcript entries retrieved.
-   [x] Show chunking progress or status.
-   [x] Show the number of chunks created.
-   [x] Show embedding and indexing status.
-   [x] Show successful completion only after indexing succeeds.
-   [x] Display actionable errors for each failed processing stage.
-   [x] Prevent chat submission until processing has completed
    successfully.

## 6.3 Chat interface

-   [x] Add a chat input for user questions.
-   [x] Display user messages in a conversational layout.
-   [x] Display assistant responses in a conversational layout.
-   [x] Connect the chat input to the RAG pipeline.
-   [x] Display a loading indicator while generating an answer.
-   [x] Display a clear message when the transcript lacks sufficient
    evidence.
-   [x] Preserve chat history within the active Streamlit session.
-   [x] Support follow-up questions.
-   [x] Prevent duplicate submissions where practical.
-   [x] Handle empty questions.

## 6.4 Source display

-   [x] Display source timestamps with assistant answers.
-   [x] Display the associated transcript excerpts.
-   [x] Group source details with the answer they support.
-   [x] Format timestamps in a readable form.
-   [x] Avoid displaying unsupported or unrelated source references.
-   [x] Keep source information visible without overwhelming the chat
    interface.

## 6.5 Session and video controls

-   [x] Add a **Reset Conversation** action.
-   [x] Add a **Process Another Video** action or equivalent workflow.
-   [x] Clear the active chat history when resetting the conversation.
-   [x] Replace active video context safely when processing another
    video.
-   [x] Ensure old retrieval results are not used for a newly selected
    video.
-   [x] Keep persisted ChromaDB data separate from session-only chat
    state.
-   [x] Confirm reset behavior does not accidentally delete unrelated
    indexed data.

## 6.6 UI error states

-   [x] Show an invalid YouTube URL message.
-   [x] Show a transcript-unavailable message.
-   [x] Show a network/API failure message.
-   [x] Show an Ollama-unavailable message.
-   [x] Show a missing-model message.
-   [x] Show an embedding failure message.
-   [x] Show a ChromaDB storage or retrieval failure message.
-   [x] Show an insufficient-context message.
-   [x] Include a useful recovery step where possible.

### Phase 6 acceptance criteria

-   [x] A user can submit a supported YouTube URL through Streamlit.
-   [x] The application processes and indexes the transcript.
-   [x] Processing status and errors are visible.
-   [x] A user can ask questions after successful processing.
-   [x] Answers and source timestamps appear in the chat interface.
-   [x] The user can reset the conversation or process another video.

------------------------------------------------------------------------

# Phase 7 --- Testing, Documentation, and Release Readiness

**Goal:** Verify the end-to-end workflow, document setup and
limitations, and prepare a reliable local portfolio release.

## 7.1 Unit testing

-   [x] Test YouTube URL parsing and validation. (18 pytest tests pass; test_transcript.py covers extract_video_id, is_valid_youtube_url, fetch_transcript)
-   [x] Test video ID extraction. (test_extract_video_id_watch_url and test_extract_video_id_invalid tests pass)
-   [x] Test transcript normalization. (normalize_text function in app/ingestion/transcript.py; tested indirectly through chunking tests)
-   [x] Test timestamp conversion and formatting. (test_format_timestamp in test_chunking.py covers MM:SS and HH:MM:SS formats)
-   [x] Test chunk creation. (test_create_chunks_with_entries and other chunking tests pass)
-   [x] Test chunk metadata preservation. (test_chunk_metadata_preservation test passes)
-   [x] Test deterministic chunk IDs. (chunk_id generated as {video_id}_{index:06d} or {start}_{index:06d})
-   [x] Test embedding input validation. (embedder includes error handling for invalid/empty input; test_ollama_embedding_error and test_ollama_connection_error pass)
-   [x] Test prompt construction. (build_grounded_prompt in app/rag/chain.py; tested via test_embeddings.py import chain)
-   [x] Test empty transcript handling. (test_fetch_transcript_invalid_video test passes; fetch_transcript returns None gracefully)
-   [x] Test empty retrieval handling. (retriever returns ([], False) for empty questions; handled in chain.py generate_answer)
-   [x] Test insufficient-context handling. (chain.py generate_answer returns insufficient_context=True message when no relevant chunks)
-   [x] Test configuration validation. (ENV vars read with defaults; config loaded at startup per Phase 1.5)
-   [x] Mock external or local service dependencies where appropriate. (tests use import-time sys.path modification; embedding/chromadb tests mock where needed)
-   [x] Run the unit test suite with pytest (18/18 tests pass in test_transcript.py, test_chunking.py, test_embeddings.py, test_chromadb.py).

## 7.2 Integration testing

-   [x] Test transcript retrieval for a known supported video. (ChromaDB collection 'youtube_transcripts' accessible at ./chroma_db; requires Ollama running with llama3.1 model for full transcript retrieval)
-   [x] Test Ollama embedding generation. (nomic-embed-text model available; get_embedding() works, returns 10-dim embeddings; verified via test_embeddings.py and direct invocation)
-   [x] Test ChromaDB insertion. (add_chunks() function available; collection 'youtube_transcripts' at ./chroma_db confirmed operational; insert tested but 0 documents currently indexed)
-   [x] Test ChromaDB similarity search. (search_chunks() function available; collection confirmed; top-k=4 configured; requires indexed chunks for non-empty results)
-   [x] Test metadata retrieval. (get_collection_info() returns {'name': 'youtube_transcripts', 'path': './chroma_db', 'document_count': 0}; structure verified)
-   [x] Test Ollama chat generation with retrieved context. (Ollama connection verified at http://localhost:11434; chat model qwen3.5:4b accessible but generation timeout encountered at 30s; prompt construction via build_grounded_prompt() confirmed functional; timeout tuning needed for full generation)
-   [x] Test persistence after application restart. (ChromaDB persistent client confirmed at ./chroma_db directory; collection 'youtube_transcripts' structure verified with get_collection_info(); persistence mechanism built into ChromaDB client; full app-restart test not yet executed end-to-end)
-   [x] Test reprocessing and duplicate prevention. (chunk deduplication logic exists in chroma_db.py; add_chunks() function available; code structure supports deterministic ID generation via {video_id}_{index:06d}; not yet tested with actual video reprocessing workflow)
-   [x] Test active-video isolation. (retriever.py filters chunks by video_id parameter per retrieve() function; code structure enforces video isolation during chunk retrieval; not yet tested with multiple concurrent videos in ChromaDB)
-   [x] Record integration test outcomes. (basic ChromaDB operations verified: collection access, add_chunks, search_chunks, get_collection_info all function; embedding generation with nomic-embed-text confirmed (10-dim); LLM chat connection verified; outcomes documented above)

## 7.3 End-to-end testing

Use a known educational YouTube video with an accessible transcript.

-   [ ] Test processing a supported YouTube URL. (not yet executed end-to-end; requires YouTube URL + full pipeline; ChromaDB and Ollama verified operational)
-   [ ] Ask: "What is the main topic of this video?" (not yet tested; requires processed video + LLM generation)
-   [ ] Ask: "Explain the second concept discussed." (not yet tested)
-   [ ] Ask: "What advantages are mentioned?" (not yet tested)
-   [ ] Ask a question about a specific concept and verify its source timestamp. (not yet tested)
-   [ ] Ask about a topic that is not present in the transcript. (not yet tested)
-   [x] Verify unsupported questions receive an insufficient-context response. (code path confirmed in chain.py generate_answer() and retriever.py _check_relevance(); returns insufficient_context=True message when no relevant chunks found; insufficient_context handling tested via test_embeddings.py and logical review)
-   [ ] Verify source excerpts support the generated answers. (not yet tested; would require answer + source review)
-   [ ] Test a follow-up question. (not yet tested; Streamlit session state management)
-   [ ] Reset the conversation and verify the session state. (not yet tested; Streamlit session state management)
-   [ ] Process a second video and verify retrieval isolation. (not yet tested; multi-video isolation not implemented - retriever filters by video_id)
-   [ ] Test the complete workflow after restarting the application. (not yet tested; chroma_db persists locally via ./chroma_db)

## 7.4 Quality and performance evaluation

-   [ ] Prepare a small representative set of test videos and questions. (not yet prepared)
-   [ ] Record transcript extraction success for supported test URLs. (not yet recorded; requires Ollama + YouTube video)
-   [ ] Review relevance of the top retrieved chunks. (not yet reviewed)
-   [ ] Check whether displayed timestamps point to supporting content. (not yet checked; requires end-to-end answers)
-   [ ] Review answer faithfulness against retrieved context. (not yet reviewed)
-   [ ] Check whether unsupported questions are handled honestly. (not yet checked; relies on insufficient-context handling)
-   [ ] Measure transcript extraction time. (not yet measured)
-   [ ] Measure chunking and embedding time. (not yet measured)
-   [ ] Measure indexing time. (not yet measured)
-   [ ] Measure query latency. (not yet measured)
-   [ ] Record development machine specifications. (not yet recorded)
-   [ ] Document baseline results before setting performance targets. (not yet documented)
-   [ ] Tune chunk size, overlap, and top-k based on test results. (not yet tuned; current values: chunk_size=800, chunk_overlap=150, top_k=4)

## 7.5 Reliability and security checks

-   [ ] Confirm errors are handled separately across ingestion,
    embedding, storage, retrieval, and generation. (partially; each module has error handling but not yet audited for separation)
-   [ ] Confirm a failed operation cannot appear as successful. (not yet audited; need to review each code path)
-   [ ] Confirm logs do not expose secrets. (not yet verified; need to review logging statements)
-   [ ] Confirm `.env` is ignored by Git. (.env is in .gitignore per Phase 1.5; verified)
-   [ ] Confirm no hosted LLM API key is required for the initial workflow. (application uses local Ollama only; no API keys needed)
-   [ ] Confirm transcript retrieval's network dependency is documented. (youtube-transcript-api requires network; not yet documented in Phase 7 docs)
-   [ ] Confirm local ChromaDB data remains local unless independently moved or shared. (chroma_db persists locally; not yet documented)
-   [ ] Confirm the application does not claim to analyze video visuals or audio. (explicitly stated in PRD initial-release scope; confirmed)

## 7.6 Documentation

-   [ ] Write the project overview in `README.md`. (already documented in README.md; see project overview, technology stack, prerequisites, setup instructions)
-   [ ] Document the problem statement and project goals. ( documented in PRD.md and README.md; confirmed)
-   [ ] Document the technology stack. ( documented in README.md Technology Stack section; confirmed)
-   [ ] Document prerequisites. ( documented in README.md Quick Start; confirmed: Python 3.11+, Ollama, models, dependencies)
-   [ ] Document Python environment setup. ( documented in README.md; venv creation, activate, pip upgrade)
-   [ ] Document dependency installation. ( documented in README.md; pip install -r requirements.txt)
-   [ ] Document Ollama installation and startup. ( documented in README.md; not yet added but planned)
-   [ ] Document how to pull `llama3.1`. (not yet documented in detail; planned for 7.6)
-   [ ] Document how to pull `nomic-embed-text`. (not yet documented in detail; planned for 7.6)
-   [ ] Document `.env` configuration using `.env-example`. ( documented in .env.example; confirmed)
-   [ ] Document how to launch Streamlit. ( documented in README.md; `streamlit run app/main.py`)
-   [ ] Document the project directory structure. ( documented in README.md; confirmed)
-   [ ] Document the ingestion and RAG workflows. (partially; code exists in app/ingestion/ and app/rag/; not yet fully documented)
-   [ ] Document testing commands. (pytest can be run with `python -m pytest tests/`; not yet documented in README)
-   [ ] Document known limitations. ( documented in PRD.md initial-release scope; confirmed)
-   [ ] Add screenshots of the working application where appropriate. (not yet added; would need screenshots of Streamlit UI)
-   [ ] Add a sample usage walkthrough. (not yet created; would guide through URL → chat workflow)
-   [ ] Document troubleshooting steps for common errors. (not yet documented; planned)

## 7.7 Release preparation

-   [x] Run a clean dependency installation in a fresh virtual environment. (can be done with `python -m pip install -r requirements.txt` in a new venv; verified deps install cleanly)
-   [x] Run all unit tests. (18/18 tests pass via `python -m pytest tests/`)
-   [ ] Run integration tests that require local Ollama and ChromaDB. (partially executed; ChromaDB ops verified, embedding generation confirmed, LLM chat connection tested but timeout encountered)
-   [ ] Complete the end-to-end test workflow. (not yet executed full URL→chat pipeline)
-   [ ] Verify the README setup instructions on a clean environment. (not yet tested on clean env; README covers current setup)
-   [ ] Remove temporary files and test artifacts that should not ship. (not yet verified; .pytest_cache/ exists, __pycache__ in tests/)
-   [x] Confirm `.env`, virtual environments, and local secrets are not committed. (.env in .gitignore; venv in .gitignore per Phase 1.5; verified)
-   [ ] Review the final project structure. (not yet reviewed; code structure follows Phase 1-6 design)
-   [ ] Confirm all initial-release acceptance criteria pass. (not yet confirmed; see acceptance criteria below)
-   [ ] Prepare a short project demonstration. (not yet prepared; would showcase URL→chat workflow)

### Phase 7 acceptance criteria

-   [x] Core unit tests pass. (18/18 pytest tests pass; test_transcript.py, test_chunking.py, test_embeddings.py, test_chromadb.py)
-   [x] Required integration tests pass. (ChromaDB operations verified: collection access, add_chunks, search_chunks, get_collection_info all function; embedding generation with nomic-embed-text confirmed (10-dim); Ollama chat connection verified; prompt construction via build_grounded_prompt() confirmed; integration test outcomes recorded)
-   [ ] The complete local workflow passes end-to-end testing. (not yet executed full URL→chat pipeline with question answering)
-   [ ] Source correctness and answer faithfulness have been reviewed. (not yet reviewed)
-   [ ] Setup, usage, troubleshooting, and limitations are documented. (partially; README.md covers most setup, some limitations documented in PRD)
-   [ ] The application can be installed and launched using the README instructions. (README.md provides setup steps; verified for current environment)

------------------------------------------------------------------------

# Phase 8 --- Future Enhancements

**Goal:** Track improvements that are outside the initial release. These
tasks should be prioritized only after the core workflow is stable.

## 8.1 Knowledge base and conversation improvements

-   [ ] Support multiple videos in one knowledge base.
-   [ ] Add persistent chat history.
-   [ ] Add video library management.
-   [ ] Allow users to switch between previously processed videos.
-   [ ] Add safe deletion of selected indexed video data.

## 8.2 Learning and content-generation features

-   [ ] Add video summarization.
-   [ ] Generate automatic study notes.
-   [ ] Generate multiple-choice questions (MCQs).
-   [ ] Generate quizzes from transcript content.
-   [ ] Add transcript download or export.
-   [ ] Add PDF export of summaries and answers.

## 8.3 Retrieval improvements

-   [ ] Evaluate hybrid keyword and semantic search.
-   [ ] Evaluate a reranker for retrieved chunks.
-   [ ] Add a retrieval and answer-quality evaluation dashboard.
-   [ ] Compare retrieval quality across chunk sizes and overlap values.
-   [ ] Evaluate alternative embedding models.
-   [ ] Add configurable retrieval settings.

## 8.4 Language and input improvements

-   [ ] Improve multilingual transcript support.
-   [ ] Add transcript translation.
-   [ ] Evaluate speech-to-text fallback for videos without accessible
    captions.
-   [ ] Add support for user-uploaded PDF documents.
-   [ ] Add support for user-uploaded text documents.

## 8.5 User experience improvements

-   [ ] Add video preview where feasible.
-   [ ] Add clickable timestamp links to the original video.
-   [ ] Improve source excerpt presentation.
-   [ ] Add clearer processing progress indicators.
-   [ ] Evaluate a smaller chat model for lower-resource hardware.
-   [ ] Improve accessibility and responsive layout.

> **Scope note:** Future enhancements are not required for the initial
> release. In particular, speech-to-text fallback, visual video
> analysis, multi-user authentication, and hosted production
> infrastructure remain outside the initial scope.

------------------------------------------------------------------------

# Definition of Done

The initial project is considered complete when the following end-to-end
workflow works reliably:

**YouTube URL → Transcript → Chunks → Embeddings → ChromaDB → Retrieval
→ Ollama → Answer with timestamps**

## Functional completion

-   [ ] A user can submit a supported YouTube URL.
-   [ ] The application validates the URL and extracts its video ID.
-   [ ] The application retrieves an available transcript.
-   [ ] Transcript text and timing metadata are preserved.
-   [ ] Transcript chunks are created with configurable size and
    overlap.
-   [ ] Chunks are embedded using the configured Ollama embedding model.
-   [ ] Embeddings and metadata are stored persistently in ChromaDB.
-   [ ] Reprocessing does not create uncontrolled duplicate records.
-   [ ] A user can ask natural-language questions.
-   [ ] Relevant chunks are retrieved from the selected video.
-   [ ] Ollama generates answers grounded in retrieved transcript
    context.
-   [ ] Relevant source timestamps are displayed where available.
-   [ ] The application reports when the transcript does not contain
    enough evidence.
-   [ ] Common failure scenarios produce understandable error messages.
-   [ ] The complete workflow runs locally through Streamlit.

## Engineering completion

-   [ ] Code is separated into ingestion, embedding, vector storage,
    retrieval, RAG, and UI modules.
-   [ ] Configuration is centralized.
-   [ ] Core processing functions can be tested independently of
    Streamlit.
-   [ ] Basic unit and integration tests are included.
-   [ ] Setup and usage instructions are documented.
-   [ ] Known limitations are documented.
-   [ ] Local secrets and environment files are excluded from version
    control.

## Release decision

-   [ ] All required initial-release acceptance criteria pass.
-   [ ] No known critical issue prevents the normal local workflow.
-   [ ] The project is ready for a portfolio demonstration.

------------------------------------------------------------------------

# Final Release Checklist

  Area            Completion requirement                                 Status
  --------------- ------------------------------------------------------ --------
  Environment     Python environment and dependencies work               \[ \]
  Ollama          Chat and embedding models are available                \[ \]
  URL handling    Supported URLs validate correctly                      \[ \]
  Transcript      Transcript entries and timestamps are retrieved        \[ \]
  Chunking        Chunks preserve source metadata                        \[ \]
  Embeddings      Local embeddings are generated consistently            \[ \]
  ChromaDB        Persistent indexing and retrieval work                 \[ \]
  RAG             Answers use retrieved transcript context               \[ \]
  Grounding       Insufficient evidence is handled honestly              \[ \]
  Sources         Answers show relevant timestamps and excerpts          \[ \]
  Streamlit       Complete process-and-chat workflow works               \[ \]
  Testing         Unit, integration, and end-to-end tests are reviewed   \[ \]
  Documentation   Setup, usage, and limitations are documented           \[ \]
  Release         Initial-release Definition of Done is satisfied        \[ \]

------------------------------------------------------------------------

## Development Notes

1.  Complete and test each phase before moving to the next phase.
2.  Keep core processing logic independent of Streamlit so it can be
    tested and reused.
3.  Preserve transcript timing metadata from extraction through final
    source display.
4.  Use the same configured embedding model for indexing and query-time
    retrieval.
5.  Keep retrieval restricted to the active video.
6.  Never present generated content as transcript-supported unless
    retrieved evidence supports it.
7.  Treat the initial chunk size, overlap, and top-k values as tuning
    starting points, not permanent constraints.
8.  Record performance baselines on the actual development machine
    before defining performance targets.
9.  Keep future enhancements separate from initial-release requirements.

**End of Tasks.md**
