# 🧠 DocuChat AI

> **Your Intelligent, General-Purpose Document Assistant.**

[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=Streamlit&logoColor=white)](https://streamlit.io)
[![LangChain](https://img.shields.io/badge/🦜_LangChain-0.1-blue?style=flat)](https://www.langchain.com)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-412991?style=flat&logo=openai&logoColor=white)](https://openai.com)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org)

**DocuChat AI** is a production-ready RAG (Retrieval-Augmented Generation) platform designed to transform how you interact with your data. Whether you are a lawyer reviewing contracts, a financial analyst crunching numbers, or a recruiter screening resumes, DocuChat AI adapts to your needs.

![DocuChat Demo](image.png)
*> Screenshots placeholder: Add a screenshot of the application here*

---

## 🚀 Key Features

### 📄 Universal Document Support
Stop converting files. DocuChat AI natively supports:
*   **PDFs**: Contracts, intense reports, and papers.
*   **Word (`.docx`)**: Memos and draft documents.
*   **Excel (`.xlsx`) & CSV**: Financial sheets and data exports.
*   **Text (`.txt`)**: Notes and logs.

### 🎭 Specialized Personas
The AI changes its "brain" based on your selected mode:
*   **⚖️ Legal Review**: Extreme conservative analysis, focusing on liabilities and dates.
*   **💰 Financial Analysis**: Extracts tables and identifies growth trends.
*   **👥 Resume Screening**: Parses skills, experience, and red flags.
*   **🔬 Research Summary**: Academic tone, focusing on methodology/conclusions.

### 🔍 Intelligent Retrieval
*   **Multi-Document Intelligence**: Upload 5 different files and ask questions that require synthesizing info from all of them.
*   **Citations**: Every claim is backed by a source (e.g., `[Source 1, Page 5]`).
*   **Session Persistence**: Your chat history is saved automatically. Close the browser and come back later to pick up where you left off.

---

## 🛠️ Tech Stack

Built with a modern, robust stack for local RAG development:
*   **Frontend**: [Streamlit](https://streamlit.io) (Simplicity & Interactivity)
*   **Orchestration**: [LangChain](https://langchain.com) (Chain management)
*   **Vector Store**: [FAISS](https://github.com/facebookresearch/faiss) (High-performance similarity search)
*   **LLM**: [OpenAI GPT-4o](https://openai.com) (SOTA Reasoning)

---

## ⚡ Quick Start

### Prerequisites
*   Python 3.10+
*   An OpenAI API Key

### Installation

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/AbhinawDwivedy/DocuChat.git
    cd DocuChat
    ```

2.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure Environment**
    Create a `.env` file in the root directory:
    ```bash
    OPENAI_API_KEY=sk-your-api-key-here
    ```

4.  **Run the Application**
    ```bash
    python -m streamlit run app.py
    ```

---

## 📚 Documentation

Detailed documentation is available for both users and developers:

*   📖 **[User Guide](USER_GUIDE.md)**: detailed instructions on how to use personas, export reports, and troubleshoot.
*   👨‍💻 **[Developer Guide](DEVELOPER_GUIDE.md)**: Architecture overview, adding new file loaders, and testing strategies.
*   📈 **[Project Report](PROJECT_REPORT.md)**: A retrospective on the challenges (state management, vectorization) and lessons learned building this app.

---

## 📁 Project Structure

```text
vibe_coded/
├── app.py                  # Main Streamlit application entry point
├── rag_engine.py           # Core RAG logic (Vector Store, Chains)
├── session_manager.py      # SQLite database handler for chat history
├── document_processor.py   # Handles loading/chunking of PDFs, DOCX, etc.
├── config.py               # Global configuration (Themes, Prompts)
├── system_prompt.yaml      # Prompt templates for different personas
└── data/                   # Local storage for database
```

## 🤝 Contributing
Contributions are welcome! Please check the [Developer Guide](DEVELOPER_GUIDE.md) for how to add new features or fix bugs.

## 📄 License
[AbhinawDwivedy](LICENSE)