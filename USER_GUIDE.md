# How to Use DocuChat AI

Welcome to **DocuChat AI**. This guide will help you get the most out of your new intelligent document assistant.

## 🚀 Getting Started
1.  **Launch the App**: Run `python -m streamlit run app.py` in your terminal.
2.  **Upload Documents**: Drag and drop PDF, Word, or Excel files into the sidebar.
3.  **Wait for Analysis**: The AI will process the text, generate a vector index, and create an **Auto-Summary**.

## 🧠 Key Features

### 1. Multi-Document Intelligence
You don't have to merge PDFs beforehand.
*   **Action**: Upload a contract, an invoice, and an email thread all at once.
*   **Query**: Ask "Does the invoice match the terms in the contract?"
*   **Result**: The AI checks both documents and cites the mismatches.

### 2. Specialized Analysis Modes
The AI changes its personality based on your needs. Select these from the sidebar:
*   **⚖️ Legal Review**: Extreme attention to verification, dates, and liability clauses.
*   **💰 Financial Analysis**: Focuses on tables, numbers, and growth trends. Uses table formatting in responses.
*   **👥 Resume Screening**: Extraction of skills, experience, and "red flags".
*   **🔬 Research Summary**: Academic tone, focusing on methodology and conclusions.

### 3. Session History
*   **Save & Return**: Every message is automatically saved to a local database.
*   **Switch Context**: Use the "History" dropdown in the sidebar to jump between different project conversations.
*   **Note**: When you reload an old chat, you must **re-upload the documents** if you want to ask *new* questions (since document memory is cleared on restart for security/memory reasons).

### 4. Exporting Reports
Turn your chat into a deliverable.
*   **Markdown**: Great for developers or for copy-pasting into Notion/Obsidian.
*   **PDF**: A professional report format suitable for emailing to a boss or client.

## 🛠️ Troubleshooting

**"I uploaded a PDF but the AI says it's empty."**
*   **Cause**: It might be a scanned image PDF (just a picture of text).
*   **Fix**: We currently rely on text-based PDFs. Try converting it to text first or using a searchable PDF.

**"The AI is hallucinating dates."**
*   **Check Citations**: Look at the `[Source 1, Page 5]` tag. If the AI can't cite it, be skeptical.
*   **Switch Mode**: Try "Legal Review" mode—it is prompted to be more conservative and factual.
