import os
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, TextLoader, UnstructuredCSVLoader, UnstructuredExcelLoader
from langchain_core.documents import Document
import config

class DocumentProcessor:
    def __init__(self):
        self.supported_extensions = config.SUPPORTED_EXTENSIONS

    def get_file_extension(self, file_path):
        return os.path.splitext(file_path)[1].lower()

    def load_document(self, file_path):
        """
        Loads a document based on its extension and returns a list of LangChain Documents.
        """
        ext = self.get_file_extension(file_path)
        
        if ext not in self.supported_extensions:
            raise ValueError(f"Unsupported file format: {ext}")

        try:
            if ext == ".pdf":
                loader = PyPDFLoader(file_path)
                return loader.load()
            
            elif ext == ".docx":
                loader = Docx2txtLoader(file_path)
                return loader.load()
            
            elif ext == ".txt":
                loader = TextLoader(file_path)
                return loader.load()
            
            elif ext == ".csv":
                loader = UnstructuredCSVLoader(file_path)
                return loader.load()
            
            elif ext == ".xlsx":
                loader = UnstructuredExcelLoader(file_path)
                return loader.load()
                
        except Exception as e:
            raise Exception(f"Error loading {ext} file: {str(e)}")

    def process_document(self, file_path):
        """
        Loads and performs initial processing on the document.
        Returns a dictionary with metadata and content chunks.
        """
        documents = self.load_document(file_path)
        
        # Add source metadata if missing
        file_name = os.path.basename(file_path)
        for doc in documents:
            if "source" not in doc.metadata:
                doc.metadata["source"] = file_name
            if "page" not in doc.metadata and "page_label" in doc.metadata:
                 doc.metadata["page"] = doc.metadata["page_label"]
            
        return documents

    def get_document_summary_prompt(self, documents):
        """
        Returns a prompt to generate a summary of the document.
        """
        # Take first 3000 characters for summary generation to avoid token limits
        # In a real app, map-reduce would be better
        text_preview = " ".join([d.page_content for d in documents])[:3000]
        
        return f"""
        Please provide a concise executive summary of the following document.
        Highlight the main purpose, key points, and any critical entities (dates, names, costs).
        
        Document Preview:
        {text_preview}
        """
