import json
import os
from pathlib import Path
import numpy as np
import faiss

from app.knowledge.loader import load_diseases
from app.rag.embedder import embed

# Define paths for saving/loading the index and metadata
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
INDEX_PATH = DATA_DIR / "diseases_index.faiss"
METADATA_PATH = DATA_DIR / "diseases_metadata.json"


def format_disease(disease):
    """
    Format a disease record into a searchable document text.
    """
    symptoms_str = "\n".join(disease["symptoms"])
    return f"Crop: {disease['crop']}\nDisease: {disease['disease']}\nSymptoms:\n{symptoms_str}"


def build_index():
    """
    Load diseases, generate search documents, generate embeddings,
    build the FAISS index, and save both index and metadata mapping.
    """
    print("Loading disease data...")
    diseases = load_diseases()
    if not diseases:
        raise ValueError("No diseases found to index. Check data/diseases/ directory.")

    print(f"Loaded {len(diseases)} diseases. Formatting search documents...")
    documents = [format_disease(d) for d in diseases]
    
    print("Generating embeddings (using sentence-transformers)...")
    embeddings = embed(documents)
    embeddings_np = np.array(embeddings).astype("float32")
    
    dimension = embeddings_np.shape[1]
    print(f"Creating FAISS IndexFlatL2 with dimension {dimension}...")
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings_np)
    
    # Ensure target directory exists
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    # Save the index
    print(f"Saving FAISS index to {INDEX_PATH}...")
    faiss.write_index(index, str(INDEX_PATH))
    
    # Save metadata (disease names/info in the same order as index)
    print(f"Saving metadata to {METADATA_PATH}...")
    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(diseases, f, indent=2)
        
    print("Index built successfully!")


if __name__ == "__main__":
    build_index()
