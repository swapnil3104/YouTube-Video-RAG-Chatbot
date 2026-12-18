
# Project Rules — YouTube Video RAG Chatbot

## 1. Project Overview

Build a local YouTube Video RAG Chatbot using Python, Streamlit, Ollama, LangChain, and ChromaDB.

The application must allow users to:
- Enter a YouTube video URL.
- Extract its available transcript.
- Process and split transcript text into chunks.
- Generate embeddings locally using Ollama.
- Store embeddings in ChromaDB.
- Ask questions about the selected video.
- Receive answers grounded in transcript content.
- View source excerpts and timestamps.

### Core Workflow

YouTube URL → Transcript Extraction → Text Processing → Chunking → Embeddings → ChromaDB → Retrieval → Ollama LLM → Answer with Sources

---

## 2. Technology Stack Rules

Use the following technologies for the initial release.

| Component | Technology |
|---|---|
| Language | Python 3.11+ |
| Frontend | Streamlit |
| LLM Runtime | Ollama |
| Chat Model | llama3.1 |
| Embedding Model | nomic-embed-text |
| RAG Framework | LangChain |
| Vector Database | ChromaDB |
| Transcript Extraction | youtube-transcript-api |
| Configuration | python-dotenv |
| Testing | pytest |

### Restrictions

- Do not introduce another frontend framework.
- Do not use hosted LLM APIs.
- Do not require external API keys for LLM generation.
- Do not replace ChromaDB without approval.
- Do not introduce unnecessary dependencies.
- Prefer local processing wherever possible.

---

## 3. Architecture Rules

Follow modular architecture.

Each module must have one clear responsibility.

### Module Responsibilities

**app/main.py**
- Streamlit application entry point.
- UI rendering.
- User interactions.
- Session-state management.
- Calling application services.

**app/ingestion/transcript.py**
- YouTube URL validation.
- Video ID extraction.
- Transcript retrieval.
- Transcript entry handling.

**app/ingestion/text_splitter.py**
- Transcript normalization.
- Text chunking.
- Timestamp preservation.
- Chunk metadata creation.

**app/embeddings/embedder.py**
- Ollama connection.
- Document embedding generation.
- Query embedding generation.
- Embedding error handling.

**app/vectorstore/chroma_db.py**
- ChromaDB initialization.
- Persistent storage.
- Document insertion.
- Duplicate prevention.
- Metadata filtering.
- Similarity search.

**app/rag/retriever.py**
- Query processing.
- Relevant chunk retrieval.
- Relevance validation.
- Video-specific retrieval.

**app/rag/chain.py**
- Prompt construction.
- Context preparation.
- Ollama LLM interaction.
- Answer generation.
- Source reference preparation.

### Architecture Requirements

- Keep UI logic separate from business logic.
- Avoid placing the entire RAG pipeline inside main.py.
- Use reusable functions and classes where appropriate.
- Avoid circular imports.
- Keep modules independently testable.
- Use dependency injection where it simplifies testing.

---

## 4. Coding Standards

### Python Standards

- Follow PEP 8.
- Use meaningful variable and function names.
- Use snake_case for variables and functions.
- Use PascalCase for classes.
- Use UPPER_CASE for constants.
- Add type hints to important functions.
- Write docstrings for public classes and functions.
- Keep functions focused and reasonably small.
- Avoid unnecessary code duplication.

### Error Handling

- Never silently ignore exceptions.
- Use specific exception handling.
- Provide meaningful error messages.
- Log technical details for debugging.
- Never expose sensitive configuration values.
- Do not return fake successful responses after failures.

### Code Quality

- Avoid hardcoded configuration values.
- Use centralized configuration.
- Avoid unnecessary global variables.
- Avoid unused imports and dead code.
- Do not introduce placeholder implementations into completed features.
- Do not leave unexplained TODO comments.

---

## 5. YouTube Transcript Rules

- Accept only supported YouTube URL formats.
- Validate the URL before transcript retrieval.
- Extract and validate the video ID.
- Use youtube-transcript-api.
- Preserve transcript text.
- Preserve start time and duration when available.
- Handle unavailable transcripts gracefully.
- Handle disabled captions and unsupported languages.
- Never fabricate transcript content.
- Never mark transcript extraction successful when retrieval fails.

### Timestamp Rules

Every transcript chunk must preserve its source timing information whenever available.

Required metadata:

- video_id
- chunk_id
- start_time
- end_time

Use seconds internally for timestamp calculations.

Format timestamps into readable time values when displaying them.

---

## 6. Text Chunking Rules

Initial configuration:

- Chunk size: 800 characters.
- Chunk overlap: 150 characters.

Rules:

- Make chunk size configurable.
- Make overlap configurable.
- Avoid losing meaningful transcript content.
- Preserve timestamp metadata.
- Preserve video identity.
- Generate deterministic chunk IDs.
- Handle empty transcripts.
- Avoid creating unnecessary empty chunks.

Do not finalize chunking parameters without evaluating retrieval quality.

---

## 7. Embedding Rules

Use Ollama with:

`nomic-embed-text`

Rules:

- Generate embeddings locally.
- Use the same embedding model for indexing and query retrieval.
- Validate embedding responses.
- Handle Ollama connection failures.
- Handle missing models.
- Do not silently switch embedding models.
- Do not mix embeddings from incompatible models in the same collection.

Embedding configuration must be centralized.

---

## 8. ChromaDB Rules

Use ChromaDB with persistent local storage.

Default path:

`./chroma_db`

Rules:

- Persist indexed data between application restarts.
- Store transcript text and metadata.
- Use deterministic document IDs.
- Prevent uncontrolled duplicate indexing.
- Separate video data logically.
- Filter retrieval using the active video ID.
- Preserve source timestamps.
- Handle insertion and retrieval errors.
- Do not delete existing indexed data unexpectedly.

### Required Metadata

Each stored document should include:

- video_id
- chunk_id
- start_time
- end_time

---

## 9. RAG Retrieval Rules

The RAG pipeline must follow this sequence:

1. Receive the user's question.
2. Generate its embedding.
3. Search ChromaDB.
4. Retrieve relevant transcript chunks.
5. Validate retrieved context.
6. Construct the prompt.
7. Send the prompt to Ollama.
8. Return the answer and source references.

### Retrieval Requirements

- Use configurable top_k.
- Initial top_k: 4.
- Retrieve only from the active video.
- Avoid irrelevant context.
- Handle empty retrieval results.
- Implement an evaluated relevance threshold.
- Never generate an answer when sufficient evidence is unavailable.

---

## 10. LLM Answer Generation Rules

Use Ollama with:

`llama3.1`

### Grounding Requirements

The LLM must:

- Answer using retrieved transcript context only.
- Avoid external assumptions.
- Never invent information.
- Never fabricate timestamps.
- Clearly indicate when evidence is insufficient.
- Distinguish explicit transcript information from unsupported assumptions.
- Include relevant source references.

### Prompt Behavior

The system prompt should communicate:

"You are a YouTube transcript-based AI assistant.

Answer the user's question using only the provided transcript context.

Do not use outside knowledge to fill missing information.

If the transcript does not contain sufficient evidence, clearly state that the answer cannot be determined from the available transcript.

Include relevant source timestamps whenever available.

Never fabricate facts, quotations, or timestamps."

### Conversation Rules

- Maintain conversation history within the active session.
- Support follow-up questions.
- Retrieve supporting evidence for every new question.
- Do not treat previous assistant responses as verified evidence.
- Reset active conversation context when switching videos.

---

## 11. Streamlit UI Rules

The interface should be simple, modern, and easy to navigate.

### Initial Screen

Display:
- Application name.
- Short application description.
- YouTube URL input.
- Process Video button.
- Processing status.

### Processed Video Screen

Display:
- Video ID or available title.
- Transcript extraction status.
- Number of transcript entries.
- Number of processed chunks.
- Chat interface.

### Chat Interface

- Use Streamlit chat components.
- Display user and assistant messages clearly.
- Display source timestamps.
- Display transcript excerpts.
- Support follow-up questions.
- Show loading and processing indicators.
- Handle errors with understandable messages.

### UI Restrictions

- Do not expose unnecessary technical information to users.
- Do not show a successful processing state before indexing completes.
- Do not enable chat before video processing succeeds.
- Do not mix data from different videos.
- Keep the interface responsive and readable.

---

## 12. Session State Rules

Use Streamlit session state to manage:

- Active video ID.
- Processing status.
- Processed video information.
- Chat history.
- Active collection or retrieval filter.
- Processing results.

Rules:

- Avoid unnecessary session-state variables.
- Initialize session state safely.
- Clear chat history when requested.
- Clear active video context when replacing a video.
- Prevent stale results from appearing after video switching.

---

## 13. Configuration Rules

Use `.env` and `.env.example`.

Expected configuration:

```env
OLLAMA_BASE_URL=http://localhost:11434

LLM_MODEL=llama3.1
EMBEDDING_MODEL=nomic-embed-text

CHROMA_DB_PATH=./chroma_db

CHUNK_SIZE=800
CHUNK_OVERLAP=150
RETRIEVER_TOP_K=4
```

Rules:

- Never commit `.env`.
- Commit `.env.example`.
- Never hardcode private configuration.
- Validate required settings at startup.
- Use sensible default values.
- Keep configuration centralized.

---

## 14. Testing Rules

Use pytest.

### Unit Testing

Test:

- YouTube URL validation.
- Video ID extraction.
- Transcript normalization.
- Timestamp conversion.
- Chunk creation.
- Metadata preservation.
- Deterministic chunk IDs.
- Embedding response handling.
- Prompt construction.
- Empty retrieval handling.

### Integration Testing

Test:

- Transcript retrieval.
- Ollama embeddings.
- ChromaDB insertion.
- ChromaDB similarity search.
- Ollama answer generation.
- Persistent storage.

### End-to-End Testing

Verify:

- User can submit a YouTube URL.
- Transcript can be extracted.
- Chunks are generated.
- Embeddings are stored.
- Questions retrieve relevant content.
- Answers contain supporting evidence.
- Timestamps are accurate.
- Unsupported questions receive insufficient-context responses.

Do not mark a feature complete until its relevant tests pass.

---

## 15. Privacy and Security Rules

- Keep LLM inference local.
- Keep embedding generation local.
- Do not expose private configuration.
- Never commit `.env`.
- Do not log sensitive information.
- Do not execute arbitrary user-provided code.
- Validate user-provided URLs.
- Handle external transcript retrieval failures safely.
- Do not transmit transcript content to unapproved external LLM services.

---

## 16. Development Workflow Rules

Follow the project phases defined in Tasks.md.

1. Project Setup.
2. Transcript Extraction.
3. Text Processing and Chunking.
4. Embeddings and ChromaDB.
5. RAG Pipeline.
6. Streamlit Integration.
7. Testing and Documentation.

### Before Implementing a Feature

- Read PRD.md.
- Read Architecture.md.
- Read Design.md.
- Read Tasks.md.
- Follow the established architecture.
- Identify dependencies.
- Understand the existing implementation.
- Plan the changes before editing.

### During Implementation

- Implement one phase at a time.
- Do not skip required phases.
- Avoid unrelated changes.
- Do not rewrite working modules unnecessarily.
- Test each module after implementation.
- Update Tasks.md when tasks are completed.
- Keep documentation synchronized with implementation.

### After Implementation

- Run relevant tests.
- Fix errors before proceeding.
- Review modified files.
- Verify the feature against its acceptance criteria.
- Summarize completed work and remaining issues.

---

## 17. AI Coding Agent Rules

When using Antigravity, OpenCode, or another AI coding agent:

- Read existing files before modifying them.
- Never assume a module exists without checking.
- Do not overwrite working code without justification.
- Do not create unnecessary files.
- Do not change the technology stack without approval.
- Do not implement out-of-scope features.
- Ask before making major architectural changes.
- Explain important implementation decisions.
- Keep changes modular.
- Run tests after meaningful changes.
- Never claim tests passed without actually running them.
- Update project documentation after relevant changes.

### Phase Completion Protocol

After every phase, provide:

1. Phase completed.
2. Files created or modified.
3. Features implemented.
4. Tests executed.
5. Test results.
6. Known issues.
7. Remaining tasks.
8. Confirmation before moving to the next phase when a checkpoint is required.

---

## 18. Out-of-Scope Restrictions

Do not implement these features in the initial release unless explicitly approved:

- Multi-video knowledge base.
- Video/audio downloading.
- Speech-to-text transcription.
- Visual video analysis.
- Livestream processing.
- User authentication.
- Hosted deployment.
- PDF question answering.
- MCQ generation.
- Automatic study notes.
- Hybrid search.
- Reranking.

These belong to the future enhancement backlog.

---

## 19. Definition of Done

A feature is complete only when:

- Implementation follows project architecture.
- Expected functionality works.
- Error handling is implemented.
- Relevant tests pass.
- No unrelated functionality is broken.
- Documentation is updated where needed.
- The implementation meets the relevant PRD acceptance criteria.

The project is complete when the entire workflow works locally:

YouTube URL → Transcript → Chunks → Embeddings → ChromaDB → Retrieval → Ollama → Answer with Timestamps.

---

## 20. Final Development Principle

Prioritize:

1. Correctness over complexity.
2. Source-grounded answers over fluent guesses.
3. Modular architecture over tightly coupled code.
4. Local processing over unnecessary external services.
5. Reliable timestamps over approximate references.
6. Tested functionality over unverified implementation.
7. A working MVP over premature advanced features.

**Always follow PRD.md as the primary product specification.**
