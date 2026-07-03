import sys
from pathlib import Path

# Reconfigure stdout to use UTF-8 to prevent unicode print issues on Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Add project root to sys.path to resolve imports correctly
project_root = Path(__file__).resolve().parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from app.agents.disease_agent import run_pipeline
from app.rag.indexer import build_index


def main():
    print("=== Krishisathi Milestone 1 Pipeline ===")
    
    # 1. Ensure RAG index exists/is built
    index_path = project_root / "data" / "diseases_index.faiss"
    if not index_path.exists():
        print("Building search index...")
        build_index()
        print("---")
        
    # 2. Run End-to-End Test
    print("Inputs:")
    print("Voice: 'Mere tomato ke patto pe peele dhabbe aa rahe hain'")
    print("Image: tomato_leaf.jpg")
    print("\nExecuting Pipeline...\n")
    
    result = run_pipeline("mock_audio.wav", "tomato_leaf.jpg")
    
    print("=== Pipeline Response ===")
    print(result)
    print("=========================")


if __name__ == "__main__":
    main()
