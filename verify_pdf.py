import os
import sys
from rag_engine import load_and_process_pdf, get_rag_chain
from dotenv import load_dotenv

# Load env vars
load_dotenv()

def verify(pdf_path):
    print(f"Testing with PDF: {pdf_path}")
    
    if not os.path.exists(pdf_path):
        print(f"Error: File not found at {pdf_path}")
        return

    if not os.getenv("OPENAI_API_KEY"):
        print("Error: OPENAI_API_KEY not found in environment variables.")
        print("Please make sure you have set it in your .env file.")
        return

    try:
        print("1. Loading and processing PDF...")
        vector_store = load_and_process_pdf(pdf_path)
        print("   - PDF loaded and vector store created.")

        print("2. Initializing RAG Chain...")
        chain = get_rag_chain(vector_store)
        print("   - Chain initialized.")

        print("3. Asking a test question...")
        question = "What is this document about? Summarize it briefly."
        print(f"   - Question: {question}")
        
        response = chain.invoke({"question": question})
        print(f"   - Answer: {response['answer']}")
        
        print("\nSUCCESS: The RAG engine is working correctly with your PDF!")

    except Exception as e:
        print(f"\nFAILURE: An error occurred: {e}")

if __name__ == "__main__":
    pdf_path = r"C:\Users\dwive\Downloads\vibe_coded\sample_health_insurance_policy.pdf"
    verify(pdf_path)
