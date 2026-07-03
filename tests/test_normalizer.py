import sys
from pathlib import Path

# Reconfigure stdout to use UTF-8 to prevent unicode print issues on Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Add project root to sys.path
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from app.language.normalizer import normalize_query


def test_normalizer():
    # Test case 1: Hindi query
    res1 = normalize_query("मेरे टमाटर के पत्तों पर पीले धब्बे हैं")
    print("\nTest 1 (Hindi):")
    print(res1)
    assert res1.crop == "Tomato", "Failed to detect Tomato in Hindi"
    assert "yellow spots" in res1.symptoms, "Failed to detect yellow spots in Hindi"
    assert res1.language == "hi", "Failed to detect Hindi language"

    # Test case 2: Hinglish query
    res2 = normalize_query("mere tamatar ke patto pe peele dhabbe hain")
    print("\nTest 2 (Hinglish):")
    print(res2)
    assert res2.crop == "Tomato", "Failed to detect Tomato in Hinglish"
    assert "yellow spots" in res2.symptoms, "Failed to detect yellow spots in Hinglish"
    assert res2.language == "hi", "Failed to detect Hinglish language"

    # Test case 3: English query
    res3 = normalize_query("tomato leaves have yellow spots")
    print("\nTest 3 (English):")
    print(res3)
    assert res3.crop == "Tomato", "Failed to detect Tomato in English"
    assert "yellow spots" in res3.symptoms, "Failed to detect yellow spots in English"
    assert res3.language == "en", "Failed to detect English language"

    # Test case 4: Unknown symptom preservation
    res4 = normalize_query("patte chipchip ho gaye hain")
    print("\nTest 4 (Unknown preservation):")
    print(res4)
    # The normalizer should retain "chipchip" (mapped or preserved)
    # Since "chipchip" is in SYMPTOM_MAP as "sticky honeydew on leaves", let's check:
    assert "sticky honeydew on leaves" in res4.symptoms, "Failed to map 'chipchip' to sticky honeydew"
    
    # Let's test a completely unknown word not in the maps:
    res4_unk = normalize_query("mere tamatar ke patte lal-pile ho gaye hain")
    print("Test 4b (Completely unknown):")
    print(res4_unk)
    # "lal-pile" should survive as an unknown symptom
    assert "lal-pile" in res4_unk.symptoms, "Failed to preserve unknown term 'lal-pile'"

    # Test case 5: Missing crop/symptom (failure handling)
    res5 = normalize_query("meri fasal kharab ho gayi")
    print("\nTest 5 (Missing details):")
    print(res5)
    assert res5.crop is None, "Expected crop to be None for general query"
    assert len(res5.symptoms) == 0, f"Expected symptoms to be empty, got {res5.symptoms}"

    print("\nAll normalizer tests passed successfully!")


if __name__ == "__main__":
    test_normalizer()
