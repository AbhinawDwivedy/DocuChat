import os

# App Configuration
APP_NAME = "DocuChat AI"
APP_TAGLINE = "Your Intelligent Document Assistant"

# Supported File Formats
SUPPORTED_EXTENSIONS = [".pdf", ".docx", ".txt", ".csv", ".xlsx"]

# File Upload Settings
MAX_FILE_SIZE_MB = 200
TEMP_DIR = "temp_uploads"

# Themes
THEMES = {
    "Light": {
        "primary": "#2563eb",
        "secondary": "#f8fafc",
        "background": "linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%)",
        "sidebar_bg": "linear-gradient(180deg, #ffffff 0%, #f1f5f9 100%)",
        "text_color": "#0f172a",
        "chat_bg": "#ffffff",
        "card_bg": "#ffffff",
        "border_color": "#e2e8f0",
        "success_bg": "#dcfce7",
        "success_text": "#166534"
    },
    "Dark": {
        "primary": "#3b82f6",
        "secondary": "#1e293b",
        "background": "linear-gradient(135deg, #0f172a 0%, #1e293b 100%)",
        "sidebar_bg": "linear-gradient(180deg, #0f172a 0%, #111827 100%)",
        "text_color": "#f8fafc",
        "chat_bg": "#1e293b",
        "card_bg": "#1e293b",
        "border_color": "#334155",
        "success_bg": "#064e3b",
        "success_text": "#6ee7b7"
    }
}

# Analysis Templates
ANALYSIS_TEMPLATES = {
    "General Q&A": {
        "description": "Ask general questions about the document",
        "prompt_key": "general_qa",
        "icon": "💬"
    },
    "Legal Review": {
        "description": "Analyze risks, obligations, and terms",
        "prompt_key": "legal_review",
        "icon": "⚖️"
    },
    "Financial Analysis": {
        "description": "Extract financial insights and trends",
        "prompt_key": "financial_analysis",
        "icon": "💰"
    },
    "Resume Screening": {
        "description": "Evaluate candidate qualifications",
        "prompt_key": "resume_screening",
        "icon": "👥"
    },
    "Research Summary": {
        "description": "Summarize academic/technical papers",
        "prompt_key": "research_summary",
        "icon": "🔬"
    }
}

# Model Configuration
DEFAULT_MODEL = "gpt-4o"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
