# Developer Guide: Extending DocuChat AI

So you want to hack on DocuChat AI? Here is how the system is architected and how you can break it (and fix it).

## 🏗️ Architecture Overview

The app follows a standard **RAG (Retrieval-Augmented Generation)** pattern with a Streamlit frontend.

```mermaid
graph TD
    A[User Uploads Files] --> B[DocumentProcessor]
    B -->|Detect Type| C{File Type?}
    C -->|PDF| D[PyPDFLoader]
    C -->|DOCX| E[Docx2txtLoader]
    C -->|XLSX| F[UnstructuredExcelLoader]
    D & E & F --> G[Text Chunks]
    G --> H[FAISS Vector Store]
    H --> I[RAG Chain]
    J[User Query] --> I
    I -->|Retrieve| K[Context]
    K --> L[LLM (GPT-4o)]
    L --> M[Answer with Citations]
```

## 🧩 Key Modules

### `app.py`
The frontend. Handles state management.
*   **Crucial**: Watch out for `st.rerun()`. Modifying `st.session_state` and then not re-running can lead to "stale" UI.

### `rag_engine.py`
The brain.
*   `create_vector_store`: Takes file paths, chunks them, and embeds them.
*   `SimpleRAGChain`: A custom class (not a standard LangChain chain) that gives us fine-grained control over the prompt templates and citation logic.

### `session_manager.py`
The memory.
*   Uses `sqlite3`.
*   Schema: `sessions` (metadata) and `messages` (content).
*   **Tip**: If the DB gets corrupted, just delete the `data/` folder. It regenerates automatically.

## 💻 How to Add a New Feature

### Adding a New File Type (e.g., JSON)
1.  **Edit `config.py`**: Add `.json` to `SUPPORTED_EXTENSIONS`.
2.  **Edit `document_processor.py`**:
    *   Import `JSONLoader` from langchain.
    *   Add a `elif ext == ".json":` block in `load_document`.

### Adding a New Persona (e.g., "Code Reviewer")
1.  **Edit `config.py`**: Add the key to `ANALYSIS_TEMPLATES`.
2.  **Edit `system_prompt.yaml`**: Add the prompt instructions under `templates`.
    *   *Tip*: Be specific! "You are a Senior Python Dev. Look for memory leaks."

## 🧪 Testing Strategies

### 1. The "Empty File" Test
Upload a 0-byte file.
*   *Expected*: The `DocumentProcessor` should catch this and raise a readable error, not crash the app.

### 2. The "Context Limit" Test
Upload a 500-page PDF.
*   *Expected*: The `RecursiveCharacterTextSplitter` handles this fine, but the *Summary Generation* might truncate the input. Check `rag_engine.py`'s `generate_summary` method—we hardcoded a slice `[:10000]` to prevent token overflow.

### 3. The "Switcheroo" Test
1.  Upload a PDF.
2.  Ask a question.
3.  Upload a *different* PDF without refreshing.
4.  *Expected*: The vector store should REBUILD. If the old answers persist, we have a stale state bug.

## 🤝 Contributing
1.  Fork the repo.
2.  Create a branch for your feature.
3.  Add it to the `README.md`.
4.  Submit a PR!
