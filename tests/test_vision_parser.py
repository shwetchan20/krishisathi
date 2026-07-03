import sys
from pathlib import Path

# Add project root to sys.path
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from app.utils.json_parser import clean_and_parse_json


def test_vision_parser_valid():
    """
    Case 1: Valid JSON input.
    """
    valid_json = '{"plant_part": "leaf", "observations": ["yellow spots", "brown lesions"], "severity": "mild", "confidence": 0.84}'
    res = clean_and_parse_json(valid_json)
    
    assert res["plant_part"] == "leaf"
    assert "yellow spots" in res["observations"]
    assert "brown lesions" in res["observations"]
    assert res["severity"] == "mild"
    assert res["confidence"] == 0.84


def test_vision_parser_markdown():
    """
    Case 2: Markdown wrapped JSON input.
    """
    markdown_json = """```json
{
  "plant_part": "leaf",
  "observations": ["yellow spots"],
  "severity": "moderate",
  "confidence": 0.75
}
```"""
    res = clean_and_parse_json(markdown_json)
    
    assert res["plant_part"] == "leaf"
    assert res["observations"] == ["yellow spots"]
    assert res["severity"] == "moderate"
    assert res["confidence"] == 0.75


def test_vision_parser_invalid():
    """
    Case 3: Completely invalid / garbage string.
    """
    garbage_input = "I think the image shows yellow spots on a leaf."
    res = clean_and_parse_json(garbage_input)
    
    # Defaults should kick in
    assert res["plant_part"] == "leaf"
    assert res["observations"] == []
    assert res["severity"] == "unknown"
    assert res["confidence"] == 0.0
