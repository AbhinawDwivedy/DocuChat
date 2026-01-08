try:
    import langchain
    print("Imported langchain")
    print(f"Path: {langchain.__path__}")
except ImportError as e:
    print(f"Failed to import langchain: {e}")

try:
    import langchain.chains
    print("Imported langchain.chains")
except ImportError as e:
    print(f"Failed to import langchain.chains: {e}")

try:
    from langchain.chains import ConversationalRetrievalChain
    print("Imported ConversationalRetrievalChain")
except ImportError as e:
    print(f"Failed to import ConversationalRetrievalChain: {e}")

try:
    import langchain_community
    print("Imported langchain_community")
except ImportError as e:
    print(f"Failed to import langchain_community: {e}")
