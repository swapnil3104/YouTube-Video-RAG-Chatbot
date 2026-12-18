# UI/UX Design Document

## YouTube Video RAG Chatbot

**Document status:** Draft\
**Version:** 1.0\
**Date:** 17 December 2026\
**Related documents:** `PRD.md`, `Architecture.md`

------------------------------------------------------------------------

## 1. Purpose

This document defines the user experience, visual direction, screen
structure, reusable interface components, interaction behavior, and
accessibility requirements for the YouTube Video RAG Chatbot.

The initial application is a local Streamlit web application. The design
prioritizes clarity, ease of use, readable answers, visible evidence,
and simple progress feedback.

## 2. Design Goals

1.  Make the primary workflow obvious: enter a video URL, process it,
    and ask questions.
2.  Keep the interface clean and focused on the video conversation.
3.  Make transcript timestamps and supporting excerpts easy to find.
4.  Communicate processing states and errors clearly.
5.  Work comfortably on desktop and adapt to smaller screens.
6.  Avoid visual clutter and unnecessary controls in the first release.

## 3. Target Experience

The intended user journey is:

``` mermaid
flowchart TD
    A[Open application] --> B[Enter YouTube URL]
    B --> C[Select Process Video]
    C --> D{Transcript available?}
    D -->|No| E[Show clear error and recovery guidance]
    D -->|Yes| F[Show video ready state]
    F --> G[Ask a question]
    G --> H[Read answer]
    H --> I[Review source timestamps]
    I --> J[Ask a follow-up question]
    J --> G
```

### Core UX principles

-   **Clear:** Use familiar labels and direct instructions.
-   **Grounded:** Make answer sources visible rather than hiding
    evidence.
-   **Responsive:** Show what the application is doing during
    long-running tasks.
-   **Honest:** Distinguish an answer from an insufficient-evidence
    response.
-   **Consistent:** Reuse the same visual language across screens and
    states.

------------------------------------------------------------------------

## 4. Visual Direction

### 4.1 Design Concept

Use a modern, minimal AI workspace aesthetic.

The interface should feel like a focused research assistant rather than
a complex analytics dashboard.

Recommended direction: - Dark-first interface with a neutral charcoal
background. - Subtle surface contrast for cards and input areas. - One
restrained accent color for primary actions and active states. - Clear
typography and comfortable line spacing. - Small, consistent icons. -
Minimal gradients, shadows, and decorative effects.

Streamlit's built-in theme configuration can be used for the first
implementation. Avoid custom CSS unless a clear UI requirement cannot be
met with native components.

### 4.2 Color Tokens

Suggested starting palette:

  Token               Suggested value   Usage
  ------------------- ----------------- -------------------------------------
  App background      `#101318`         Main application background
  Primary surface     `#191F27`         Cards and panels
  Secondary surface   `#222A35`         Input areas and source panels
  Primary text        `#F3F4F6`         Main content
  Secondary text      `#A8B0BC`         Supporting labels
  Accent              `#6C8CFF`         Primary buttons and active elements
  Success             `#22C55E`         Completed processing
  Warning             `#F59E0B`         Recoverable warnings
  Error               `#EF4444`         Failures

These are design suggestions, not strict requirements. Check contrast in
the implemented theme.

### 4.3 Typography

Recommended: - Use the platform's clean sans-serif font stack. - Page
title: approximately 28--32 px. - Section heading: approximately 18--22
px. - Body text: approximately 14--16 px. - Supporting labels:
approximately 12--13 px. - Code and technical identifiers: monospace.

Prioritize readability over fitting more content into a screen.

### 4.4 Spacing and Shape

Suggested spacing scale: - 4 px: very small icon/text gap. - 8 px:
compact component gap. - 12 px: related content spacing. - 16 px:
standard component spacing. - 24 px: section spacing. - 32 px: major
layout separation.

Use consistent rounded corners, approximately 8--12 px for cards and
input containers. Keep borders subtle.

------------------------------------------------------------------------

## 5. Information Architecture

The initial application should have one primary workspace.

``` text
YouTube Video RAG Chatbot
│
├── Header
│   ├── Product name
│   └── Local model status
│
├── Video Input Section
│   ├── YouTube URL input
│   ├── Process Video button
│   └── Processing status
│
├── Active Video Section
│   ├── Video title or ID
│   ├── Processing summary
│   └── Change / reset video action
│
└── Chat Workspace
    ├── Conversation messages
    ├── Answer source references
    └── Question input
```

Do not add a complex multi-page navigation system in the first release.

------------------------------------------------------------------------

## 6. Screen Design Specifications

### 6.1 Main Workspace --- Empty State

**Purpose:** Help a first-time user understand what to do.

Layout: 1. Product title and short description. 2. YouTube URL input. 3.
Primary Process Video button. 4. Short note explaining transcript
availability. 5. Optional setup status for Ollama.

Suggested copy:

**Title:** YouTube Video RAG Chatbot

**Description:** Add a YouTube video and ask questions about its
transcript.

**Input label:** YouTube video URL

**Placeholder:** Paste a YouTube link here...

**Primary action:** Process Video

**Helper text:** The video must have a transcript accessible through the
configured transcript provider.

Empty-state behavior: - Do not show a chat input as active before a
video is processed. - Explain that a video needs to be processed before
questions can be answered. - Keep the initial screen visually simple.

### 6.2 Processing State

**Purpose:** Show progress and prevent uncertainty while the transcript
is being indexed.

Suggested stages: 1. Validating YouTube URL. 2. Retrieving transcript.
3. Preparing transcript chunks. 4. Generating embeddings. 5. Saving to
ChromaDB. 6. Preparing chat workspace.

UI behavior: - Display a spinner or progress indicator. - Show the
current stage in plain language. - Disable duplicate processing actions
while an ingestion operation is running. - Show success only after
vector storage completes. - Show a useful error if any required stage
fails.

Do not display fabricated percentage completion. Use stage-based
progress unless actual measurable progress is available.

### 6.3 Video Ready State

**Purpose:** Confirm that the video has been indexed and is ready for
questions.

Display: - Video title when available; otherwise show a video
identifier. - Processing success indicator. - Transcript language when
available. - Number of transcript chunks indexed. - Change video or
reset action.

Suggested copy:

**Status:** Video ready

**Description:** Your video transcript has been processed. You can now
ask questions about its content.

Avoid displaying technical metadata that does not help the user.

### 6.4 Chat Workspace

**Purpose:** Provide a focused conversational experience.

Layout: - Conversation history in the main area. - User and assistant
messages visually differentiated. - Question input near the bottom. -
Source references directly below the corresponding assistant answer.

Suggested first assistant message:

> Hi! I've processed your video. Ask me about its concepts,
> explanations, examples, or key takeaways.

Suggested input placeholder:

`Ask a question about this video...`

Behavior: - Pressing Enter or submitting the input sends the question. -
Show the user's question immediately. - Display a loading indicator
while retrieval and generation are running. - Preserve previous messages
within the active Streamlit session. - Keep source references attached
to the answer they support. - Clear or separate chat history when
switching to a different video.

### 6.5 Answer and Sources

**Purpose:** Make the generated answer easy to read and verify.

Answer layout:

``` text
AI Assistant

[Generated answer in readable paragraphs]

Sources
------------------------------------------------
[02:15] Transcript excerpt supporting the answer
[05:40] Another relevant transcript excerpt
```

Source component requirements: - Show timestamp as `MM:SS` or `HH:MM:SS`
for longer videos. - Show a short transcript excerpt. - Keep source
references grouped with their answer. - Use the original transcript
timing metadata. - Do not display a source if its metadata is missing or
invalid. - Do not invent clickable video links unless the URL and
timestamp are constructed and validated correctly.

If clickable timestamp links are implemented, they should open the
original video at the relevant start time.

### 6.6 Insufficient Context State

**Purpose:** Avoid misleading users when the retrieved transcript does
not support an answer.

Suggested copy:

> I couldn't find enough information in this video's transcript to
> answer that confidently. Try asking about a topic that is discussed in
> the video.

Behavior: - Do not present a guessed answer as fact. - If useful, show
the closest retrieved transcript passages as possible context, clearly
labeled as related passages rather than proof. - Allow the user to ask
another question.

### 6.7 Error States

Use concise, actionable messages.

  -----------------------------------------------------------------------
  Situation                           Suggested message
  ----------------------------------- -----------------------------------
  Empty URL                           Please enter a YouTube video URL.

  Invalid URL                         This doesn't look like a supported
                                      YouTube URL. Check the link and try
                                      again.

  Transcript unavailable              No accessible transcript was found
                                      for this video.

  Ollama unavailable                  Couldn't connect to Ollama. Start
                                      Ollama and try again.

  Model missing                       The required local model is not
                                      installed. Follow the setup
                                      instructions to download it.

  Processing failure                  The video could not be processed.
                                      Please try again.

  Answer generation failure           I couldn't generate an answer right
                                      now. Please try again.
  -----------------------------------------------------------------------

Show technical details only in an optional developer/debug area, not as
the primary user-facing message.

------------------------------------------------------------------------

## 7. Reusable UI Components

  -----------------------------------------------------------------------
  Component               Responsibility          Key states
  ----------------------- ----------------------- -----------------------
  AppHeader               Product identity and    Default, Ollama
                          status                  unavailable

  YouTubeURLInput         Accept a video URL      Empty, valid, invalid

  ProcessVideoButton      Start ingestion         Enabled, loading,
                                                  disabled

  ProcessingStatus        Communicate ingestion   Idle, processing,
                          stage                   success, error

  VideoSummary            Display active video    Empty, ready
                          details                 

  ChatMessage             Display user or         User, assistant
                          assistant content       

  ChatInput               Accept a question       Empty, typing,
                                                  submitting

  SourceReference         Display evidence and    Available, unavailable
                          timestamp               

  ErrorNotice             Explain a failure and   Warning, error
                          recovery                

  ResetVideoAction        Switch or clear active  Available, confirming
                          video                   
  -----------------------------------------------------------------------

Use Streamlit's native components where possible: - `st.title` -
`st.caption` - `st.text_input` - `st.button` - `st.status` -
`st.spinner` - `st.progress` - `st.chat_message` - `st.chat_input` -
`st.expander` - `st.columns` - `st.container`

------------------------------------------------------------------------

## 8. Interaction and State Design

### 8.1 Application States

``` mermaid
stateDiagram-v2
    [*] --> Empty
    Empty --> Validating: Submit URL
    Validating --> Processing: URL valid
    Validating --> Error: URL invalid
    Processing --> Ready: Indexing successful
    Processing --> Error: Processing failed
    Error --> Empty: Retry or reset
    Ready --> Chatting: Submit question
    Chatting --> Ready: Answer displayed
    Ready --> Empty: Change video
    Chatting --> Empty: Change video
```

### 8.2 Interaction Rules

-   Process Video is available only when the URL field has a value.
-   Prevent duplicate ingestion requests while processing is active.
-   Do not enable question input until indexing has succeeded.
-   Do not update the active video context until the new video has been
    successfully processed.
-   Keep chat history scoped to the active video.
-   A new video should not inherit old video messages or source
    references.
-   Keep the UI responsive and provide feedback for long-running model
    calls.

### 8.3 Session State

Suggested Streamlit session state:

  Key                   Type             Description
  --------------------- ---------------- -------------------------
  `active_video_id`     string or null   Selected video
  `video_processed`     boolean          Indexing completion
  `video_metadata`      dict             Available video details
  `messages`            list             Conversation messages
  `processing_status`   string           Current ingestion stage
  `last_error`          string or null   Latest error

Keep persistent transcript vectors in ChromaDB, not in Streamlit session
state.

------------------------------------------------------------------------

## 9. Responsive Design

### Desktop

-   Use a centered content area with a comfortable maximum width.
-   Keep the URL input and process action together.
-   Give the conversation the largest share of the available space.
-   Keep source excerpts visually grouped under their answers.

### Tablet

-   Reduce horizontal padding.
-   Allow the URL input and action to wrap or stack.
-   Keep message content readable.

### Mobile

-   Use a single-column layout.
-   Make inputs and primary actions full width.
-   Avoid side-by-side controls that become too narrow.
-   Keep timestamps and excerpts readable without horizontal scrolling.

The initial development priority is desktop usability, with basic
responsive behavior for smaller screens.

------------------------------------------------------------------------

## 10. Accessibility and Usability

-   Use clear labels for all inputs and actions.
-   Do not rely on color alone to communicate success or failure.
-   Maintain sufficient text/background contrast.
-   Use meaningful button labels.
-   Keep keyboard navigation usable.
-   Avoid excessively small text.
-   Provide status text in addition to spinners.
-   Use descriptive source labels and timestamps.
-   Ensure errors explain what the user can do next.

------------------------------------------------------------------------

## 11. Streamlit Implementation Guidance

### 11.1 Suggested Main Screen Structure

``` python
import streamlit as st

st.set_page_config(
    page_title="YouTube Video RAG Chatbot",
    page_icon="🎥",
    layout="wide"
)

st.title("YouTube Video RAG Chatbot")
st.caption("Ask questions about the content of a YouTube video.")

with st.container(border=True):
    video_url = st.text_input(
        "YouTube video URL",
        placeholder="Paste a YouTube link here..."
    )

    process_clicked = st.button(
        "Process Video",
        type="primary",
        disabled=not bool(video_url.strip())
    )

if st.session_state.get("video_processed", False):
    st.success("Video ready. Ask a question about its transcript.")

    for message in st.session_state.get("messages", []):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input("Ask a question about this video...")
```

This is a layout starting point. Connect the actions to the ingestion
and RAG services rather than leaving them as UI-only behavior.

### 11.2 Theme Configuration

A starting `.streamlit/config.toml`:

``` toml
[theme]
base = "dark"
primaryColor = "#6C8CFF"
backgroundColor = "#101318"
secondaryBackgroundColor = "#191F27"
textColor = "#F3F4F6"
font = "sans serif"

[server]
headless = true
```

Adjust theme tokens after reviewing the actual application in a browser.

### 11.3 CSS Policy

Prefer native Streamlit controls and theme settings. Add custom CSS only
for a documented need, keep it small, and verify it across supported
screen sizes. Avoid relying on unstable internal Streamlit DOM
selectors.

------------------------------------------------------------------------

## 12. UX Acceptance Criteria

The design is accepted when:

1.  A first-time user can identify where to paste a YouTube URL.
2.  The primary processing action is clearly visible.
3.  The interface communicates each major processing stage.
4.  A successful video is clearly identified as ready.
5.  Users cannot submit questions before video processing completes.
6.  User and assistant messages are visually distinct.
7.  Answers are readable and source references are easy to locate.
8.  Timestamps are displayed in a consistent format.
9.  Insufficient-context responses are clearly different from normal
    answers.
10. Errors include actionable recovery guidance.
11. Changing videos clears or separates the previous conversation.
12. The interface remains usable on desktop and smaller screens.

------------------------------------------------------------------------

## 13. Design Scope by Release

### Initial Release

-   Single workspace.
-   YouTube URL input.
-   Transcript processing status.
-   Active video summary.
-   Conversational chat.
-   Answer source excerpts and timestamps.
-   Error and insufficient-context states.
-   Basic dark theme.

### Later Enhancements

-   Video thumbnail and embedded player.
-   Clickable timestamp navigation.
-   Suggested questions.
-   Video summary panel.
-   Chat history browser.
-   Multiple-video workspace.
-   Export notes and answers.
-   Study mode with MCQs and flashcards.
-   Light/dark theme toggle.

Do not implement later enhancements until the core ingestion and
question-answering workflow is stable.

------------------------------------------------------------------------

## 14. Final Design Principle

The product should make one task feel effortless:

**Paste a YouTube link → Process the transcript → Ask a question → Read
a grounded answer → Verify it using timestamps.**

Every visual and interaction decision should support this workflow.

------------------------------------------------------------------------

**End of Design Document**
