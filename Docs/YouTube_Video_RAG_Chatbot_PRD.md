# Product Requirements Document (PRD)

## YouTube Video RAG Chatbot

**Document status:** Draft\
**Version:** 1.0\
**Date:** 17 December 2026\
**Project type:** Personal / portfolio project\
**Primary platform:** Local web application

------------------------------------------------------------------------

## 1. Product Overview

The YouTube Video RAG Chatbot is an application that lets users ask
questions about the content of a YouTube video. A user submits a
supported YouTube URL, the application extracts the available
transcript, processes it into searchable chunks, stores embeddings in
ChromaDB, and uses a locally running Ollama language model to generate
answers grounded in the retrieved transcript.

The initial release focuses on a single video per active session,
transcript-based question answering, and source references with
timestamps.

### 1.1 Product Vision

Make long-form video content easier to understand, search, and study by
allowing users to interact with it through a conversational interface.

### 1.2 Problem Statement

Finding a specific explanation or fact in a long YouTube video can
require manually scrubbing through the video or reading the entire
transcript. Viewers need a faster way to locate relevant information and
ask follow-up questions while retaining traceability to the original
video.

### 1.3 Proposed Solution

Provide a simple Streamlit interface where users can: - Submit a YouTube
video URL. - Process the video's available transcript. - Ask
natural-language questions about the video. - Receive answers grounded
in retrieved transcript passages. - Review the source passages and
timestamps used to construct an answer.

------------------------------------------------------------------------

## 2. Goals and Non-Goals

### 2.1 Goals

1.  Build an end-to-end Retrieval-Augmented Generation (RAG) pipeline in
    Python.
2.  Run the chat LLM and embedding model locally through Ollama.
3.  Use ChromaDB as the persistent vector store.
4.  Extract transcript text and timestamp metadata from supported
    YouTube videos.
5.  Split transcripts into overlapping chunks while preserving source
    timestamps.
6.  Retrieve semantically relevant transcript chunks for each question.
7.  Generate answers based only on retrieved video context.
8.  Display source references, including timestamps where available.
9.  Provide a usable Streamlit interface.
10. Structure the code into modular components that are easy to test and
    extend.

### 2.2 Non-Goals for the Initial Release

The first release will not: - Download or process the actual video or
audio. - Perform speech-to-text transcription for videos without an
accessible transcript. - Analyze visual scenes, slides, or on-screen
text. - Support real-time livestream processing. - Guarantee transcript
availability for every YouTube video. - Provide multi-user
authentication or hosted production infrastructure. - Support
large-scale concurrent workloads. - Claim that generated answers are
always correct.

------------------------------------------------------------------------

## 3. Target Users and Use Cases

### 3.1 Target Users

-   Students learning from educational YouTube videos.
-   Developers following technical tutorials.
-   Researchers reviewing talks, lectures, and interviews.
-   Content consumers who want to search or summarize long videos.

### 3.2 Core User Stories

  -----------------------------------------------------------------------
  ID                      User story              Priority
  ----------------------- ----------------------- -----------------------
  US-01                   As a user, I want to    Must
                          enter a YouTube URL so  
                          I can process a video.  

  US-02                   As a user, I want to    Must
                          know whether transcript 
                          extraction succeeded.   

  US-03                   As a user, I want to    Must
                          ask questions about the 
                          processed video.        

  US-04                   As a user, I want       Must
                          answers based on the    
                          transcript rather than  
                          unsupported guesses.    

  US-05                   As a user, I want to    Must
                          see source timestamps   
                          so I can verify an      
                          answer in the video.    

  US-06                   As a user, I want to    Should
                          ask follow-up questions 
                          in the same session.    

  US-07                   As a user, I want       Must
                          useful errors when a    
                          URL or transcript       
                          cannot be processed.    

  US-08                   As a user, I want       Should
                          previously processed    
                          data to remain          
                          available locally.      

  US-09                   As a user, I want to    Should
                          clear or replace the    
                          active video context.   
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 4. Scope and Functional Requirements

### 4.1 YouTube URL Input and Validation

**FR-01:** The application shall accept standard YouTube watch URLs and
supported short URLs.

**FR-02:** The application shall extract and validate the video ID
before attempting transcript retrieval.

**FR-03:** The application shall reject malformed or unsupported URLs
with a clear message.

**FR-04:** The application shall identify the selected video in the
interface where metadata is available.

### 4.2 Transcript Extraction

**FR-05:** The application shall retrieve available transcript entries
using the YouTube Transcript API.

**FR-06:** Each transcript entry shall retain its text and timing
metadata, including start time and duration when supplied by the API.

**FR-07:** The application shall handle unavailable transcripts,
disabled captions, unsupported languages, and retrieval failures
gracefully.

**FR-08:** The application shall not silently substitute fabricated
transcript content.

**FR-09:** The initial implementation shall support transcript languages
exposed by the API, with language selection or fallback behavior
documented.

### 4.3 Text Processing and Chunking

**FR-10:** The application shall normalize transcript text without
removing meaningful content.

**FR-11:** The application shall split transcript content into
manageable, overlapping chunks.

**FR-12:** Each chunk shall retain metadata sufficient to identify its
video and source time range.

**FR-13:** Chunk size and overlap shall be configurable.

**Initial tuning values (to be validated):** - Chunk size: approximately
800 characters. - Chunk overlap: approximately 150 characters.

These are starting values, not fixed product constraints. The
implementation may use token-aware splitting if appropriate.

### 4.4 Embedding Generation

**FR-14:** The application shall generate embeddings locally using the
Ollama embedding model `nomic-embed-text`.

**FR-15:** The application shall use the same embedding model and
compatible embedding configuration for indexing and query-time
retrieval.

**FR-16:** Embedding failures shall be surfaced with actionable error
messages.

### 4.5 Vector Storage

**FR-17:** The application shall store transcript chunk embeddings in
ChromaDB.

**FR-18:** The vector store shall persist locally between application
restarts.

**FR-19:** Each stored chunk shall include its text and metadata, such
as video ID, chunk ID, and time range.

**FR-20:** Reprocessing the same video shall not create uncontrolled
duplicate records. The system shall use deterministic IDs or an
equivalent deduplication strategy.

**FR-21:** The application shall keep video data logically separated so
retrieval for one video does not unintentionally include another video's
chunks.

### 4.6 Retrieval

**FR-22:** For each user question, the application shall generate a
query embedding using the configured embedding model.

**FR-23:** The retriever shall search ChromaDB for the most relevant
transcript chunks.

**FR-24:** The number of retrieved chunks shall be configurable.

**FR-25:** The application shall avoid generating an answer when
retrieval returns no sufficiently relevant context; it should explain
that the transcript does not provide enough information.

### 4.7 Answer Generation

**FR-26:** The application shall use the Ollama chat model `llama3.1`
for answer generation in the initial configuration.

**FR-27:** The prompt shall instruct the model to answer using only the
retrieved transcript context.

**FR-28:** The model shall be instructed to state when the provided
context does not contain the answer.

**FR-29:** The response shall include relevant source references and
timestamps when available.

**FR-30:** The application shall retain conversation history for
follow-up questions within the active session, while ensuring that
retrieved evidence remains grounded in the selected video's transcript.

### 4.8 Streamlit User Interface

**FR-31:** The application shall provide a YouTube URL input field and a
Process Video action.

**FR-32:** The interface shall display processing progress or status
messages.

**FR-33:** The interface shall provide a chat input for questions after
successful processing.

**FR-34:** The interface shall display user messages and assistant
responses in a conversational layout.

**FR-35:** The interface shall display source timestamps and transcript
excerpts associated with answers.

**FR-36:** The user shall be able to reset the active conversation or
process another video.

**FR-37:** The interface shall clearly communicate errors and recovery
steps.

------------------------------------------------------------------------

## 5. Non-Functional Requirements

### 5.1 Performance

-   Transcript processing should provide progress or status feedback.
-   Retrieval should return a response within a practical time for a
    locally running model and a typical video transcript.
-   The application should avoid unnecessarily re-embedding an unchanged
    transcript.
-   Performance targets will be measured on the development machine and
    documented after a baseline test.

### 5.2 Reliability

-   Errors in URL validation, transcript extraction, embedding, storage,
    retrieval, and generation shall be handled separately.
-   A failed processing operation shall not leave the application in a
    misleading successful state.
-   The application shall preserve useful diagnostic information in logs
    without exposing secrets.

### 5.3 Privacy and Local Processing

-   Chat generation and embedding generation shall run through the
    user's local Ollama service.
-   Transcript retrieval depends on the YouTube Transcript API and
    network availability.
-   The initial application shall not require an external hosted LLM API
    key.
-   User data and local ChromaDB files shall remain on the user's
    machine unless the user independently moves or shares them.

### 5.4 Maintainability

-   Code shall be separated into ingestion, embedding, vector storage,
    retrieval, RAG, and UI modules.
-   Configuration shall be centralized.
-   Core processing functions shall be testable independently of
    Streamlit.
-   Dependencies and setup instructions shall be documented.

### 5.5 Compatibility

-   Initial development target: Windows 10/11.
-   Python: 3.11 or newer, subject to dependency compatibility.
-   Ollama must be installed and its local service accessible.
-   The application should be designed to remain portable to Linux and
    macOS.

------------------------------------------------------------------------

## 6. Proposed Technology Stack

  --------------------------------------------------------------------------
  Layer                   Technology                 Responsibility
  ----------------------- -------------------------- -----------------------
  Programming language    Python                     Application
                                                     implementation

  User interface          Streamlit                  URL input and chat
                                                     experience

  LLM runtime             Ollama                     Local model inference

  Chat model              `llama3.1`                 Context-grounded answer
                                                     generation

  Embedding model         `nomic-embed-text`         Transcript and query
                                                     embeddings

  RAG framework           LangChain                  Integration and
                                                     pipeline components

  Transcript extraction   `youtube-transcript-api`   Retrieve available
                                                     captions

  Text splitting          LangChain text splitters   Create overlapping
                                                     chunks

  Vector database         ChromaDB                   Store and search
                                                     embeddings

  Configuration           `python-dotenv`            Load local environment
                                                     settings

  Testing                 pytest                     Unit and integration
                                                     tests
  --------------------------------------------------------------------------

Dependency versions shall be pinned in the project after a clean
installation and compatibility test.

------------------------------------------------------------------------

## 7. High-Level System Architecture

``` mermaid
flowchart TD
    A[User enters YouTube URL] --> B[Validate URL and extract video ID]
    B --> C[Retrieve YouTube transcript]
    C --> D[Normalize transcript entries]
    D --> E[Split into overlapping chunks]
    E --> F[Preserve timestamp metadata]
    F --> G[Generate embeddings with Ollama]
    G --> H[(ChromaDB)]

    I[User asks a question] --> J[Generate query embedding]
    J --> K[Retrieve relevant chunks]
    H --> K
    K --> L{Relevant context found?}
    L -->|No| M[Explain insufficient transcript evidence]
    L -->|Yes| N[Build context-grounded prompt]
    N --> O[Ollama LLM]
    O --> P[Answer with source timestamps]
    M --> Q[Streamlit chat interface]
    P --> Q
```

### 7.1 Data Flow

**Ingestion flow** 1. Receive a YouTube URL. 2. Validate the URL and
extract the video ID. 3. Retrieve transcript entries. 4. Normalize text
and retain timing metadata. 5. Split entries into chunks. 6. Generate
embeddings. 7. Store chunks, embeddings, and metadata in ChromaDB.

**Question-answering flow** 1. Receive a user question. 2. Embed the
question. 3. Retrieve relevant chunks from the selected video. 4. Check
whether useful context was found. 5. Build a prompt containing the
retrieved context and question. 6. Generate a response using Ollama. 7.
Display the answer and its source references.

------------------------------------------------------------------------

## 8. Proposed Project Structure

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

The structure may evolve as implementation details become clearer, but
responsibilities should remain modular.

------------------------------------------------------------------------

## 9. Configuration

Example `.env.example`:

``` env
OLLAMA_BASE_URL=http://localhost:11434
LLM_MODEL=llama3.1
EMBEDDING_MODEL=nomic-embed-text

CHROMA_DB_PATH=./chroma_db

CHUNK_SIZE=800
CHUNK_OVERLAP=150
RETRIEVER_TOP_K=4
```

Actual `.env` files containing local or private configuration must not
be committed to version control.

------------------------------------------------------------------------

## 10. User Experience Requirements

### 10.1 Initial Screen

The home screen should include: - Product name: YouTube Video RAG
Chatbot. - Short explanation of the application. - YouTube URL input. -
Process Video button. - Processing status area.

### 10.2 Processed Video State

After successful processing, display: - Video identifier or available
video title. - Transcript extraction status. - Number of transcript
entries or chunks processed. - Chat interface.

### 10.3 Chat Experience

Each assistant response should ideally contain: - A clear, concise
answer. - Source timestamp or time range. - A short transcript excerpt
or source detail. - A transparent insufficient-context response when
appropriate.

### 10.4 Error States

The UI should distinguish: - Invalid YouTube URL. - Transcript
unavailable. - Network or API failure. - Ollama unavailable. - Model not
installed. - Embedding failure. - ChromaDB storage or retrieval
failure. - No relevant transcript context found.

------------------------------------------------------------------------

## 11. Development Plan and Milestones

  ------------------------------------------------------------------------
  Phase             Name              Deliverables      Exit criteria
  ----------------- ----------------- ----------------- ------------------
  1                 Project Setup     Environment,      App runs locally
                                      dependencies,     and Ollama models
                                      Ollama models,    are available
                                      Streamlit shell   

  2                 Transcript        URL validation    Transcript entries
                    Extraction        and transcript    and timestamps are
                                      module            retrieved for a
                                                        supported test
                                                        video

  3                 Text Processing   Normalization and Chunks retain
                                      chunking          correct source
                                                        metadata

  4                 Embeddings and    Embedding module  Chunks can be
                    ChromaDB          and persistent    indexed and
                                      vector store      retrieved

  5                 RAG Pipeline      Retriever,        Questions receive
                                      prompt, Ollama    context-grounded
                                      response          answers
                                      generation        

  6                 Streamlit         Complete user     User can process a
                    Integration       workflow and      video and chat
                                      source display    with it

  7                 Testing and       Tests, README,    Core acceptance
                    Documentation     limitations, demo criteria pass
  ------------------------------------------------------------------------

Each phase should be completed and tested before proceeding to the next
phase.

------------------------------------------------------------------------

## 12. Acceptance Criteria

The initial release is considered complete when:

1.  A user can enter a supported YouTube URL.
2.  The application validates the URL and extracts its video ID.
3.  The application retrieves an available transcript.
4.  Transcript timing information is preserved through chunking.
5.  Transcript chunks are embedded using the configured Ollama embedding
    model.
6.  Embeddings and metadata are stored persistently in ChromaDB.
7.  A user can submit a natural-language question.
8.  The application retrieves relevant chunks from the selected video.
9.  Ollama generates an answer grounded in the retrieved context.
10. The application displays relevant source timestamps where available.
11. The application communicates when the transcript does not contain
    enough evidence.
12. Common failure scenarios produce understandable error messages.
13. The complete workflow runs locally through Streamlit.

------------------------------------------------------------------------

## 13. Testing Strategy

### 13.1 Unit Tests

Test individual functions for: - YouTube URL parsing and validation. -
Transcript normalization. - Timestamp conversion and formatting. - Chunk
creation and metadata preservation. - Deterministic chunk IDs. - Prompt
construction. - Empty transcript and empty retrieval handling.

### 13.2 Integration Tests

Test: - Transcript retrieval for a known supported video. - Ollama
embedding generation. - ChromaDB insertion and similarity search. -
Ollama chat generation with retrieved context. - Persistence after
application restart.

### 13.3 End-to-End Tests

Use a known educational video with an accessible transcript.

Example test questions: - What is the main topic of this video? -
Explain the second concept discussed. - What advantages are mentioned? -
At what point does the speaker explain a particular concept? - Does the
video discuss a topic that is not present in the transcript?

Expected behavior: - Answers should be supported by transcript
evidence. - Source timestamps should correspond to retrieved transcript
sections. - Unsupported questions should receive an honest
insufficient-context response.

------------------------------------------------------------------------

## 14. Risks, Constraints, and Mitigations

  -----------------------------------------------------------------------
  Risk or constraint      Impact                  Mitigation
  ----------------------- ----------------------- -----------------------
  Transcript is           Video cannot be indexed Explain the limitation;
  unavailable                                     consider a separate
                                                  transcription feature
                                                  in a later release

  YouTube API behavior    Transcript retrieval    Isolate transcript
  changes                 may fail                logic and test API
                                                  compatibility

  Local hardware is       Slow model inference    Offer a smaller Ollama
  limited                                         model configuration

  Poor chunk boundaries   Retrieval quality       Tune chunk size and
                          decreases               overlap using test
                                                  questions

  Irrelevant retrieval    Incorrect or            Add relevance checks
                          unsupported answer      and improve retrieval
                                                  evaluation

  Duplicate indexing      Storage grows           Use deterministic IDs
                          unnecessarily           and re-indexing rules

  Timestamp metadata is   Sources become          Preserve timing
  lost                    difficult to verify     metadata throughout
                                                  ingestion

  Model hallucinates      User may receive        Use strict grounding
                          unsupported information prompts and show
                                                  evidence
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 15. Future Enhancements

These features are outside the initial release and may be prioritized
after the core application works:

1.  Multiple-video knowledge base.
2.  Video summarization.
3.  Automatic study notes.
4.  MCQ and quiz generation.
5.  Multilingual transcript support and translation.
6.  Chat history persistence.
7.  Transcript download or export.
8.  PDF export of summaries and answers.
9.  Hybrid search using keyword and semantic retrieval.
10. Reranking retrieved chunks.
11. Support for user-uploaded PDF and text documents.
12. Speech-to-text fallback for videos without accessible captions.
13. Improved UI with video preview and clickable timestamp links.
14. Retrieval and answer-quality evaluation dashboard.

------------------------------------------------------------------------

## 16. Success Metrics

The project should be evaluated using measurable tests rather than
relying only on whether the application runs.

  -----------------------------------------------------------------------
  Metric                              Evaluation approach
  ----------------------------------- -----------------------------------
  Transcript extraction success       Percentage of supported test URLs
                                      processed successfully

  Retrieval relevance                 Human review of the top retrieved
                                      chunks for a test-question set

  Source correctness                  Whether displayed timestamps point
                                      to supporting transcript content

  Answer faithfulness                 Whether claims in answers are
                                      supported by retrieved context

  Unsupported-answer behavior         Whether the system declines to
                                      guess when evidence is absent

  Processing time                     Time to extract, chunk, embed, and
                                      index a test transcript

  Query latency                       Time from question submission to
                                      displayed answer
  -----------------------------------------------------------------------

Initial targets should be set after collecting baseline measurements on
the development machine and a representative test set.

------------------------------------------------------------------------

## 17. Assumptions and Open Decisions

### Assumptions

-   The user has a Windows development environment.
-   Python and Ollama can be installed locally.
-   The user can run the selected Ollama models within available
    hardware resources.
-   The first version processes videos with transcripts accessible
    through the chosen transcript library.
-   Streamlit is sufficient for the initial user interface.

### Open Decisions

-   Whether to support multiple transcript languages in the first
    release.
-   Whether to use a token-aware or character-based chunking strategy.
-   Whether to add a reranker after baseline retrieval evaluation.
-   Whether processed video metadata should be stored in a separate
    database.
-   Which smaller chat model should be offered as a hardware fallback.

------------------------------------------------------------------------

## 18. Definition of Done

The project is done when the complete local workflow works reliably:

**YouTube URL → Transcript → Chunks → Embeddings → ChromaDB → Retrieval
→ Ollama → Answer with timestamps**

The implementation must include modular code, basic tests, setup
instructions, documented limitations, and a working Streamlit interface.

------------------------------------------------------------------------

**End of PRD**
