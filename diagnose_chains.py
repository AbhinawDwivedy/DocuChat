try:
    from langchain.chains import ConversationalRetrievalChain
    print("SUCCESS: langchain.chains")
except ImportError:
    print("FAIL: langchain.chains")

try:
    from langchain.chains.conversational_retrieval.base import ConversationalRetrievalChain
    print("SUCCESS: langchain.chains.conversational_retrieval.base")
except ImportError:
    print("FAIL: langchain.chains.conversational_retrieval.base")

try:
    from langchain_community.chains import ConversationalRetrievalChain
    print("SUCCESS: langchain_community.chains")
except ImportError:
    print("FAIL: langchain_community.chains")

import langchain
print(f"Langchain version: {langchain.__version__}")
