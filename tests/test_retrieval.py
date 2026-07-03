import sys
from pathlib import Path

# Reconfigure stdout to use UTF-8 to prevent unicode print issues on Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Add project root to sys.path
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from app.rag.retriever import retrieve_diseases
from app.rag.indexer import build_index
from app.language.normalizer import normalize_query


def test_retrieval():
    # Build index if not present
    index_path = project_root / "data" / "diseases_index.faiss"
    if not index_path.exists():
        print("Index not found, building first...")
        build_index()
        
    test_cases = [
        {
            "query": "tomato brown spots yellow halo",
            "expected_top": ["Early Blight"]
        },
        {
            "query": "rice leaves have brown lesions",
            "expected_top": ["Brown Spot"]
        },
        {
            "query": "cotton leaves curling and white insects",
            "expected_top": ["Whitefly", "Leaf Curl Virus"]
        },
        {
            "query": "yellow mosaic on soybean leaves",
            "expected_top": ["Yellow Mosaic"]
        }
    ]
    
    print("=== Running RAG Retrieval Tests ===")
    
    for i, tc in enumerate(test_cases, 1):
        query = tc["query"]
        expected = tc["expected_top"]
        print(f"\nQuery {i}: {query}")
        
        # Create NormalizedQuery
        norm_query = normalize_query(query)
        print(f"Normalized: crop='{norm_query.crop}', symptoms={norm_query.symptoms}")
        
        response = retrieve_diseases(norm_query, top_k=3)
        assert not response["needs_clarification"], "Unexpected clarification request"
        
        results = response["results"]
        print("Retrieved:")
        for item in results:
            disease_obj = item["disease"]
            score = item["score"]
            confidence = item["confidence"]
            
            # Print confidence with visual indicator
            indicator = "🟢" if confidence == "high" else "🟡" if confidence == "medium" else "🔴"
            print(f"  {indicator} {disease_obj.disease:<20} score={score:.2f} ({confidence})")
            
        # Verify that all expected diseases are in the returned results
        returned_names = [item["disease"].disease for item in results]
        for exp in expected:
            assert exp in returned_names, f"Expected '{exp}' to be in results {returned_names} for query '{query}'"
            
    print("\nAll RAG Retrieval tests passed successfully!")


if __name__ == "__main__":
    test_retrieval()
