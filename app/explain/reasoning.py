from typing import List, Optional


def generate_matched_reasons(crop: Optional[str], symptoms: List[str]) -> List[str]:
    """
    Generates explainability checklist items explaining why a result was predicted.
    """
    reasons = []
    if crop:
        reasons.append(f"{crop} crop identified")
    else:
        reasons.append("Crop context not identified from inputs")
        
    for sym in symptoms:
        # Capitalize and format symptom detected
        symptom_clean = sym.strip().capitalize()
        reasons.append(f"{symptom_clean} detected")
        
    return reasons


def generate_next_steps(confidence: str) -> List[str]:
    """
    Generates deterministic, actionable advice for farmers based on prediction confidence.
    """
    confidence_lower = confidence.lower()
    
    if confidence_lower == "high":
        return [
            "Apply recommended organic treatment.",
            "Inspect nearby plants.",
            "Continue monitoring."
        ]
    elif confidence_lower == "medium":
        return [
            "Observe symptoms for 2-3 days.",
            "Remove affected leaves.",
            "Monitor disease spread."
        ]
    else:
        # Low confidence or clarification fallbacks
        return [
            "Upload a closer image.",
            "Mention visible spots or insects.",
            "Retake photo in daylight."
        ]
