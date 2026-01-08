import streamlit as st
import os
import tempfile
import config
from rag_engine import create_vector_store, get_rag_chain
from document_processor import DocumentProcessor
from export_utils import export_to_markdown, export_to_pdf
from session_manager import SessionManager

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title=config.APP_NAME,
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- SESSION STATE INITIALIZATION ---
if "conversation" not in st.session_state:
    st.session_state.conversation = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "processed_files" not in st.session_state:
    st.session_state.processed_files = []
if "current_theme" not in st.session_state:
    st.session_state.current_theme = "Light"
if "doc_summary" not in st.session_state:
    st.session_state.doc_summary = None
if "suggested_questions" not in st.session_state:
    st.session_state.suggested_questions = []
if "session_id" not in st.session_state:
    st.session_state.session_id = None

db = SessionManager()

# --- THEME HANDLING ---
def apply_theme():
    theme = config.THEMES[st.session_state.current_theme]
    st.markdown(f"""
    <style>
        /* Import Fonts */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        
        /* Main Container */
        .stApp {{
            background: {theme['background']};
            font-family: 'Inter', sans-serif;
            color: {theme['text_color']};
        }}
        
        /* Sidebar */
        [data-testid="stSidebar"] {{
            background: {theme['sidebar_bg']};
            border-right: 1px solid {theme['border_color']};
        }}
        
        /* Typography */
        h1, h2, h3, .big-font {{
            color: {theme['text_color']} !important;
        }}
        
        p, .stMarkdown {{
            color: {theme['text_color']};
        }}
        
        /* Chat Messages */
        .stChatMessage {{
            background: {theme['chat_bg']};
            border: 1px solid {theme['border_color']};
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        }}
        
        /* User Message */
        div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {{
            background: {theme['primary']};
            border: none;
        }}
        
        div[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) p {{
            color: #ffffff !important;
        }}
        
        /* Buttons */
        .stButton > button {{
            background: {theme['primary']};
            color: white;
            border-radius: 8px;
            border: none;
            padding: 0.5rem 1rem;
            transition: all 0.2s;
        }}
        
        .stButton > button:hover {{
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            transform: translateY(-1px);
        }}
        
        /* Inputs */
        .stTextInput input, .stSelectbox div[data-testid="stMarkdownContainer"] {{
            color: {theme['text_color']};
        }}
        
        /* Custom Classes */
        .info-box {{
            padding: 1rem;
            border-radius: 8px;
            background: {theme['card_bg']};
            border: 1px solid {theme['border_color']};
            margin-bottom: 1rem;
        }}
        
        .source-tag {{
            font-size: 0.75rem;
            background: {theme['border_color']};
            padding: 2px 6px;
            border-radius: 4px;
            margin-right: 4px;
        }}

        .sidebar-header {{
            font-size: 1.5rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
            background: linear-gradient(90deg, {theme['primary']}, #8b5cf6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        
        .question-chip {{
            display: inline-block;
            padding: 0.5rem 1rem;
            background: {theme['card_bg']};
            border: 1px solid {theme['border_color']};
            border-radius: 20px;
            margin: 0.25rem;
            font-size: 0.9rem;
            cursor: pointer;
            transition: all 0.2s;
        }}
        
        .question-chip:hover {{
            background: {theme['primary']};
            color: white;
            border-color: {theme['primary']};
        }}
    </style>
    """, unsafe_allow_html=True)

apply_theme()

# --- SIDEBAR ---
with st.sidebar:
    st.markdown(f'<div class="sidebar-header">{config.APP_NAME}</div>', unsafe_allow_html=True)
    st.markdown(f"*{config.APP_TAGLINE}*")
    
    st.markdown("---")
    
    # Theme Toggle
    col_theme, col_reset = st.columns([2, 1])
    with col_theme:
        new_theme = st.selectbox(
            "Theme", 
            ["Light", "Dark"], 
            index=0 if st.session_state.current_theme == "Light" else 1,
            label_visibility="collapsed"
        )
        if new_theme != st.session_state.current_theme:
            st.session_state.current_theme = new_theme
            st.rerun()

    with col_reset:
        if st.button("➕", help="New Chat"):
            st.session_state.messages = []
            st.session_state.conversation = None
            st.session_state.processed_files = []
            st.session_state.doc_summary = None
            st.session_state.suggested_questions = []
            st.session_state.session_id = None
            st.rerun()

    # Session History
    st.markdown("### 🕒 History")
    sessions = db.list_sessions()
    if sessions:
        selected_session = st.selectbox(
            "Past Chats", 
            sessions, 
            format_func=lambda s: f"{s['title'][:20]}... ({s['updated_at'][:10]})",
            label_visibility="collapsed"
        )
        if st.button("Load Chat"):
            st.session_state.session_id = selected_session['id']
            st.session_state.messages = db.get_messages(selected_session['id'])
            st.rerun()

    # File Upload
    st.markdown("### 📂 Documents")
    uploaded_files = st.file_uploader(
        "Upload files", 
        type=[ext.replace(".", "") for ext in config.SUPPORTED_EXTENSIONS],
        accept_multiple_files=True,
        label_visibility="collapsed"
    )
    
    # Process Files Button
    if uploaded_files:
        if st.button("Analyze Documents", type="primary", use_container_width=True):
            with st.spinner("Processing documents..."):
                try:
                    # Save to temp
                    file_paths = []
                    if not os.path.exists(config.TEMP_DIR):
                        os.makedirs(config.TEMP_DIR)
                        
                    for uploaded_file in uploaded_files:
                        file_path = os.path.join(config.TEMP_DIR, uploaded_file.name)
                        with open(file_path, "wb") as f:
                            f.write(uploaded_file.getbuffer())
                        file_paths.append(file_path)
                    
                    # Create Vector Store & Chain
                    vector_store = create_vector_store(file_paths)
                    st.session_state.conversation = get_rag_chain(vector_store)
                    st.session_state.processed_files = [f.name for f in uploaded_files]
                    
                    # Create Session if New
                    if not st.session_state.session_id:
                        title = f"Chat about {uploaded_files[0].name}"
                        st.session_state.session_id = db.create_session(title)
                    
                    # Generate Summary & Questions
                    with st.spinner("Generating summary..."):
                        st.session_state.doc_summary = st.session_state.conversation.generate_summary()
                        st.session_state.suggested_questions = st.session_state.conversation.generate_suggested_questions()
                        
                        # Save system init message (optional, but good for context)
                        # db.add_message(st.session_state.session_id, "system", f"Analyzed {len(uploaded_files)} files.")
                    
                    # Cleanup
                    for path in file_paths:
                        os.unlink(path)
                        
                    st.success(f"Successfully processed {len(uploaded_files)} documents!")
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"Error: {str(e)}")

    # Active Files Display
    if st.session_state.processed_files:
        st.markdown(f"<div class='info-box'><b>Active Documents:</b><br>{'<br>'.join(['• ' + f for f in st.session_state.processed_files])}</div>", unsafe_allow_html=True)

    # Export Options
    if st.session_state.messages:
        st.markdown("### 📤 Export Chat")
        col_pdf, col_md = st.columns(2)
        with col_pdf:
            pdf_data = export_to_pdf(st.session_state.messages)
            st.download_button(
                label="PDF",
                data=pdf_data,
                file_name="chat_history.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        with col_md:
            md_data = export_to_markdown(st.session_state.messages)
            st.download_button(
                label="Markdown",
                data=md_data,
                file_name="chat_history.md",
                mime="text/markdown",
                use_container_width=True
            )

    # Analysis Tools (Only if Conversation Active)
    if st.session_state.conversation:
        st.markdown("### 🛠️ Analysis Tools")
        
        # Template Selection
        selected_template = st.selectbox(
            "Analysis Mode",
            options=list(config.ANALYSIS_TEMPLATES.keys()),
            format_func=lambda x: f"{config.ANALYSIS_TEMPLATES[x]['icon']} {x}"
        )
        
        # Update Chain Template
        template_key = config.ANALYSIS_TEMPLATES[selected_template]["prompt_key"]
        st.session_state.conversation.set_template(template_key)
        
        st.caption(config.ANALYSIS_TEMPLATES[selected_template]["description"])

# --- MAIN CHAT AREA ---

# Welcome Screen (Only if no messages AND no conversation)
if not st.session_state.messages and not st.session_state.conversation:
    st.markdown(f"""
    <div style="text-align: center; padding: 3rem; max-width: 700px; margin: 0 auto;">
        <h1 style="font-size: 3rem; margin-bottom: 1rem;">👋 Welcome to {config.APP_NAME}</h1>
        <p style="font-size: 1.2rem; opacity: 0.8; margin-bottom: 2rem;">
            {config.APP_TAGLINE}. Upload any document to get started.
        </p>
        <div style="display: flex; gap: 1rem; justify-content: center; flex-wrap: wrap;">
            <div class="info-box" style="flex: 1; min-width: 200px;">
                <h3>📄 Multiple Formats</h3>
                <p>PDF, DOCX, TXT, Excel, CSV</p>
            </div>
            <div class="info-box" style="flex: 1; min-width: 200px;">
                <h3>🤖 Specialized AI</h3>
                <p>Legal, Financial, & Technical Analysis</p>
            </div>
            <div class="info-box" style="flex: 1; min-width: 200px;">
                <h3>🔍 Smart Search</h3>
                <p>Semantic search with citations</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Document Summary
if st.session_state.doc_summary:
    with st.expander("📝 Document Executive Summary", expanded=True):
        st.markdown(st.session_state.doc_summary)

# Suggested Questions
if st.session_state.suggested_questions and not st.session_state.messages:
    st.markdown("### 💡 Suggested Questions")
    cols = st.columns(len(st.session_state.suggested_questions))
    for i, question in enumerate(st.session_state.suggested_questions):
        with cols[i]:
            if st.button(question.strip(), key=f"q_{i}", use_container_width=True):
                # Save User, Generate AI, Save AI
                msg_content = question.strip()
                st.session_state.messages.append({"role": "user", "content": msg_content})
                
                # Save to DB
                if st.session_state.session_id:
                    db.add_message(st.session_state.session_id, "user", msg_content)
                
                st.rerun()

# Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "sources" in message and message["sources"]:
            with st.expander("📚 View Sources"):
                for source in message["sources"]:
                    st.markdown(f"- {source}")

# User Input
if prompt := st.chat_input("Ask about your documents..."):
    if not st.session_state.conversation:
        st.warning("👆 Please upload a document first to start chatting.")
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})
        # Save to DB
        if st.session_state.session_id:
             db.add_message(st.session_state.session_id, "user", prompt)
        st.rerun()

# Generate Response Logic (Handles both text input and button clicks)
if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = st.session_state.conversation.invoke({"question": st.session_state.messages[-1]["content"]})
                answer = response['answer']
                sources = response.get('sources', [])
                
                st.markdown(answer)
                if sources:
                    with st.expander("📚 View Sources"):
                        for source in sources:
                            st.markdown(f"- {source}")
                
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": answer,
                    "sources": sources
                })
                
                # Save to DB
                if st.session_state.session_id:
                    db.add_message(st.session_state.session_id, "assistant", answer, sources)
                
                st.rerun()
            except Exception as e:
                st.error(f"An error occurred: {e}")

    

