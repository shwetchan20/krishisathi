import json
from pathlib import Path


def load_diseases():
    diseases = []
    # Make sure we search relative to the project root if run from anywhere,
    # or just use Path("data/diseases") as specified.
    # To be robust, let's locate data/diseases relative to the current file or project root.
    # The prompt explicitly specifies Path("data/diseases"):
    base_dir = Path(__file__).resolve().parent.parent.parent
    data_dir = base_dir / "data" / "diseases"
    
    for file in data_dir.glob("*.json"):
        with open(file, encoding="utf-8") as f:
            diseases.append(json.load(f))

    return diseases
