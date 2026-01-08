# DocuChat AI - Project Retrospective

## What We Built
We transformed a niche health insurance policy analyzer into **DocuChat AI**, a general-purpose, enterprise-grade document intelligence platform.

**Core Capabilities:**
*   **Universal Document Support**: Moved beyond simple PDFs to support Word Docs (`.docx`), Excel spreadsheets (`.xlsx`), CSV data files, and plain text.
*   **Memory & Persistence**: Implemented a SQLite-backed session manager, allowing users to pause and resume conversations days later without losing context.
*   **Intelligent Analysis**:
    *   **Auto-Summarization**: Generating executive summaries the moment a document is uploaded.
    *   **Proactive Questions**: The AI doesn't just wait for you; it suggests three insightful questions to kickstart the analysis.
    *   **Specialized Personas**: We built a "persona engine" that switches the AI's prompting strategy based on the task (e.g., "Legal Review" vs. "Financial Analysis").
*   **Citation & Verification**: Every answer now includes specific source citations (e.g., `[Source 1, Page 5]`), grounding the AI's hallucinations in fact.
*   **Exportability**: One-click export to PDF and Markdown, turning chat sessions into shareable reports.

## Challenges Encountered

### 1. The "State Management" Traps
Streamlit's execution model is unique—it reruns the entire script on every interaction.
*   **The Challenge**: When adding the "Suggested Questions" buttons, clicking a button would trigger a rerun, but the event loop would sometimes miss the button press or reset the chat history if not handled correctly in `st.session_state`.
*   **The Fix**: We had to carefully architect the `st.session_state` to decouple "User Input" from "UI Triggers". We unified them into a single message appending logic that survives reruns.

### 2. Multi-Format Vectorization
Not all text is created equal.
*   **The Challenge**: Chunking a dense legal PDF is different from chunking a sparse Excel row. A standard 1000-character chunk might break a CSV row in half, making it nonsense to the AI.
*   **The Limitation**: Currently, we treat all text similarly using `RecursiveCharacterTextSplitter`.
*   **Future Improvement**: We need format-aware splitters (e.g., splitting Excel by rows, not characters).

### 3. Session Persistence vs. Vector Store
*   **The Challenge**: We save the *chat history* in SQLite, but the *Vector Store* (the AI's brain of the document) is in memory (FAISS).
*   **The Limitation**: If you reload a chat from yesterday, you see the messages, but you can't *ask new questions* until you re-upload the documents.
*   **The Surprise**: Users expect the document to "live" in the chat forever. To fix this, we'd need a persistent Vector Database (like Chroma or Pinecone) instead of the in-memory FAISS.

## Surprises
*   **Prompt Templating Power**: I was surprised by how much *better* the answers got just by switching the system prompt from "You are a helpful assistant" to "You are a meticulous Legal Analyst." The underlying model didn't change, but the quality of output skyrocketed.
*   **Streamlit's Flexibility**: With some custom CSS injection, we completely completely changed the vibe from "Data Science Prototype" to "SaaS Product" without using a frontend framework like React.

## Current Limitations
*   **No OCR**: If you upload a scanned image PDF, the current loader (`pypdf`) will see blank text. We need Tesseract or AWS Textract for this.
*   **Memory Volatility**: As mentioned, if the server restarts, the Vector Stores are gone. You have to re-process documents.
*   **Single-Turn Reasoning**: The current "Agent" is just a prompt persona. It doesn't actually have a "loop" to think, search, think again, and then answer (ReAct pattern). It does one retrieval and one generation.

## Future Roadmap
1.  **True Agentic Workflow**: Implement LangGraph to allow the AI to say "I need to check the document again" before answering.
2.  **Persistent Embeddings**: Switch to ChromaDB to save valid document embeddings to disk.
3.  **Optical Character Recognition (OCR)**: Integrate `unstructured.io` to handle scanned contracts.
