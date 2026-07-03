import os

# Force offline mode to prevent network requests for cached models
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

from sentence_transformers import SentenceTransformer

# Load model globally (will use cached weights)
model = SentenceTransformer("all-MiniLM-L6-v2")


def embed(texts):
    return model.encode(texts)
