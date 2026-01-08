try:
    import torch
    print(f"Torch version: {torch.__version__}")
except ImportError as e:
    print(f"Torch import failed: {e}")

try:
    from sentence_transformers import SentenceTransformer
    print("SentenceTransformers imported.")
    model = SentenceTransformer("all-MiniLM-L6-v2")
    print("Model loaded successfully.")
except ImportError as e:
    print(f"SentenceTransformers import failed: {e}")
except Exception as e:
    print(f"Model load failed: {e}")
