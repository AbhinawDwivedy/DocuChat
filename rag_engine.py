import os
import yaml
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from document_processor import DocumentProcessor
import config

load_dotenv()

def load_system_prompts():
    """Load system prompts from yaml file"""
    try:
        with open("system_prompt.yaml", "r") as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        return {"base_instruction": "You are a helpful assistant.", "templates": {}}

SYSTEM_PROMPTS = load_system_prompts()

def create_vector_store(file_paths):
    """
    Processes multiple files and creates a single vector store.
    """
    processor = DocumentProcessor()
    all_chunks = []
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        length_function=len
    )

    for path in file_paths:
        documents = processor.process_document(path)
        chunks = text_splitter.split_documents(documents)
        all_chunks.extend(chunks)

    if not all_chunks:
        raise ValueError("No content found in uploaded documents.")

    # Create Embeddings and Vector Store
    model_name = config.EMBEDDING_MODEL
    embeddings = HuggingFaceEmbeddings(model_name=model_name)
    
    vector_store = FAISS.from_documents(all_chunks, embeddings)
    
    return vector_store

def load_and_process_pdf(file_path):
    """
    Legacy wrapper.
    """
    return create_vector_store([file_path])


class SimpleRAGChain:
    def __init__(self, vector_store, model_name=config.DEFAULT_MODEL):
        self.vector_store = vector_store
        
        # Check for Azure
        api_base = os.getenv("OPENAI_API_BASE", "") or os.getenv("AZURE_OPENAI_ENDPOINT", "")
        if "azure" in api_base.lower():
            from langchain_openai import AzureChatOpenAI
            self.llm = AzureChatOpenAI(
                azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
                api_key=os.getenv("AZURE_OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY"),
                azure_deployment=model_name,
                api_version=os.getenv("OPENAI_API_VERSION", "2024-02-15-preview"),
                temperature=0.3
            )
        else:
            self.llm = ChatOpenAI(model_name=model_name, temperature=0.3)
            
        self.retriever = vector_store.as_retriever(search_kwargs={"k": 5})
        self.chat_history = []
        self.current_template = "general_qa"

    def set_template(self, template_key):
        if template_key in SYSTEM_PROMPTS["templates"]:
            self.current_template = template_key

    def split_into_paragraphs(self, text):
        """Helper to split text into paragraphs for citation"""
        return [p for p in text.split('\n\n') if p.strip()]

    def invoke(self, input_dict):
        question = input_dict.get("question")
        
        # 1. Retrieve
        docs = self.retriever.invoke(question)
        
        # Format context with source info
        context_parts = []
        sources = set()
        
        for i, doc in enumerate(docs):
            page_info = f"[Page {doc.metadata.get('page', 'N/A')}]"
            content = doc.page_content.replace('\n', ' ')
            context_parts.append(f"Source {i+1} {page_info}: {content}")
            sources.add(f"{doc.metadata.get('source', 'Unknown')} {page_info}")
            
        context_text = "\n\n".join(context_parts)
        
        # 2. Select System Prompt
        base_instruction = SYSTEM_PROMPTS.get("base_instruction", "")
        template_instruction = SYSTEM_PROMPTS.get("templates", {}).get(self.current_template, "")
        
        full_system_prompt = f"""{base_instruction}

        CURRENT TASK INSTRUCTION:
        {template_instruction}
        
        Use the following pieces of retrieved context to answer the question.
        Refer to sources as "[Page X]" or "[Source Y]" where appropriate.
        If you don't know the answer, just say that you don't know.
        
        Context:
        {context_text}
        """
        
        messages = [
            ("system", full_system_prompt),
            ("user", question)
        ]
        
        response = self.llm.invoke(messages)
        
        return {
            "answer": response.content,
            "sources": list(sources)
        }

    def generate_summary(self):
        """Generates an executive summary of the document context."""
        instruction = "Provide a comprehensive executive summary of the uploaded documents. focusing on key objectives, important entities, dates, and critical findings."
        
        # We'll use a specific invocation for this
        messages = [
            ("system", "You are an expert analyst. Summarize the provided documents."),
            ("user", instruction)
        ]
        
        # In a real RAG, we might pass the full context or a specific summary chain. 
        # Here we'll rely on the model's knowledge if context is large, or retrieve heavily.
        # For simplicity in this demo, we'll ask it to summarize based on a broad retrieval.
        
        docs = self.retriever.invoke("summary key points overview objective")
        context_text = "\n\n".join([d.page_content for d in docs])
        
        prompt = f"""
        Based on the following document context, provide a structured executive summary.
        
        Context:
        {context_text[:10000]} 
        """
        
        response = self.llm.invoke([("user", prompt)])
        return response.content

    def generate_suggested_questions(self):
        """Generates 3 suggested follow-up questions."""
        docs = self.retriever.invoke("key topics importance")
        context_text = "\n\n".join([d.page_content for d in docs])
        
        prompt = f"""
        Based on the following document context, generate 3 specific, insightful questions that a user might want to ask.
        Return ONLY the questions, one per line.
        
        Context:
        {context_text[:5000]}
        """
        
        response = self.llm.invoke([("user", prompt)])
        return response.content.split('\n')

def get_rag_chain(vector_store):
    """
    Returns a RAG chain instance.
    """
    model_name = os.getenv("OPENAI_MODEL", config.DEFAULT_MODEL)
    return SimpleRAGChain(vector_store, model_name)


