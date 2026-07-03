import re
from typing import List
from app.utils.logger import log
from app.models.disease import NormalizedQuery

# Mapping dictionaries
CROP_MAP = {
    # Hindi/Hinglish
    "tamatar": "Tomato",
    "टमाटर": "Tomato",
    "kapas": "Cotton",
    "कपास": "Cotton",
    "soyabean": "Soybean",
    "soya": "Soybean",
    "सोयाबीन": "Soybean",
    "dhan": "Rice",
    "chawal": "Rice",
    "धान": "Rice",
    "चावल": "Rice",
    # English
    "tomato": "Tomato",
    "cotton": "Cotton",
    "soybean": "Soybean",
    "rice": "Rice"
}

SYMPTOM_MAP = {
    # Yellow spots
    "peele dhabbe": "yellow spots",
    "peela dhabba": "yellow spots",
    "पीले धब्बे": "yellow spots",
    "पीला धब्बा": "yellow spots",
    "yellow spots": "yellow spots",
    "yellow spot": "yellow spots",
    
    # Brown spots
    "bhure dhabbe": "brown spots",
    "bhoore dhabbe": "brown spots",
    "bhura dhabba": "brown spots",
    "bhoora dhabba": "brown spots",
    "भूरे धब्बे": "brown spots",
    "भूरा धब्बा": "brown spots",
    "brown spots": "brown spots",
    "brown spot": "brown spots",
    
    # Late blight symptoms
    "dark water-soaked spots": "dark water-soaked spots",
    "water-soaked": "dark water-soaked spots",
    "geele dhabbe": "dark water-soaked spots",
    "fafund": "white fungal growth under leaves",
    "fafundi": "white fungal growth under leaves",
    "white fungal": "white fungal growth under leaves",
    "rotting": "rapid leaf rotting",
    "galna": "rapid leaf rotting",
    "stem lesions": "brown stem lesions",
    
    # Septoria Leaf Spot symptoms
    "circular spots": "small circular spots",
    "gol dhabbe": "small circular spots",
    "grey centers": "dark brown margins with grey centers",
    "gray centers": "dark brown margins with grey centers",
    "early leaf drop": "early leaf drop",
    "patte gir": "early leaf drop",
    
    # Leaf Curl Virus symptoms
    "leaf curling": "curled leaves",
    "curling": "curled leaves",
    "curled": "curled leaves",
    "mud rahe": "curled leaves",
    "mudna": "curled leaves",
    "पत्ते मुड़ रहे": "curled leaves",
    "moti vein": "thickening of veins",
    "vein thickening": "thickening of veins",
    "thickening of veins": "thickening of veins",
    "nasein moti": "thickening of veins",
    "stunted": "stunted plant growth",
    "chota pauda": "stunted plant growth",
    
    # Whitefly symptoms
    "honeydew": "sticky honeydew on leaves",
    "chipchip": "sticky honeydew on leaves",
    "sticky": "sticky honeydew on leaves",
    "safed makkhi": "visible tiny white insects under leaves",
    "safed keeda": "visible tiny white insects under leaves",
    "safed keede": "visible tiny white insects under leaves",
    "white insects": "visible tiny white insects under leaves",
    "whitefly": "visible tiny white insects under leaves",
    "sooty mold": "sooty mold growth",
    "kaali fafund": "sooty mold growth",
    
    # Aphid symptoms
    "aphids": "small green or black insects clustered on new growth",
    "lahi": "small green or black insects clustered on new growth",
    
    # Soybean Rust symptoms
    "grey spots": "tiny grey spots on lower leaves",
    "pustules": "reddish brown pustules on undersides",
    "defoliation": "premature defoliation",
    "jhadna": "premature defoliation",
    
    # Yellow Mosaic symptoms
    "yellow patches": "bright yellow patches on leaves",
    "yellow patch": "bright yellow patches on leaves",
    "peele patch": "bright yellow patches on leaves",
    "mosaic": "mottled green and yellow patterns",
    "चितकबरा": "mottled green and yellow patterns",
    
    # Rice Blast symptoms
    "spindle": "spindle-shaped lesions",
    "blast": "spindle-shaped lesions",
    "tana tootna": "lesions on nodes causing stem breakage",
    "node breakage": "lesions on nodes causing stem breakage",
    
    # Rice Brown Spot symptoms
    "oval spots": "oval or circular spots",
    "drying": "leaves drying up",
    "sukh rahe": "leaves drying up"
}

# Standard filler words to filter out for extracting unknown symptoms
FILLER_WORDS = {
    # English
    "mere", "ke", "patto", "pe", "aa", "rahe", "hain", "par", "hai", "leaves",
    "have", "on", "my", "plants", "pauda", "paude", "mein", "ko", "se", "aur",
    "and", "with", "is", "are", "the", "a", "an", "of", "in", "for", "to", "has",
    "se", "ho", "gaye", "gayee", "gaya", "meri", "fasal", "kharab", "hua", "hue",
    "huin", "kuch", "ho", "raha", "hi", "bhi", "thi", "tha", "rahi", "hien", "he",
    "pe", "per", "ho", "gaya", "gaye", "chuka", "h", "pr", "ko", "ki", "ka",
    "hmaray", "hamare", "humare", "lekar", "tha", "huye", "pattiyan", "patti",
    "pattey", "patta", "patte", "leaf", "plant", "crop", "fasal", "khet", "per",
    "upon", "is", "about", "getting", "some", "showing", "look", "like", "looks",
    "gayi", "gai", "gayee",
    # Pronouns & Whisper hallucinations
    "you", "thank", "thanks", "watching", "subscribe", "channel", "video", 
    "subtitles", "subtitle", "translated", "by", "i", "me", "my", "we", "us", 
    "our", "he", "him", "his", "she", "her", "it", "its", "they", "them", "their",
    "you're", "your",
    # Hindi Devanagari
    "मेरे", "के", "पत्तों", "पर", "पीले", "धब्बे", "हैं", "है", "हो", "गए", "गई", 
    "मेरी", "फसल", "खराब", "पौधा", "पौधे", "में", "और", "से", "आ", "रहे"
}

def detect_language(text: str) -> str:
    """
    Detect if text is Hindi, Hinglish, or English.
    """
    # Check for Devanagari script (Hindi)
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    
    # Check for common Hinglish pronouns/verbs
    hinglish_words = {"mere", "tamatar", "patto", "pe", "ho", "gaye", "hain", "ke", "bhi", "se", "chawal", "dhan", "kapas"}
    words = set(re.findall(r"\b\w+\b", text.lower()))
    if words.intersection(hinglish_words):
        return "hi"
        
    return "en"

def normalize_query(text: str) -> NormalizedQuery:
    """
    Parses natural language query into crop, mapped symptoms,
    and preserves unknown symptoms.
    """

    text = text.strip()

    if not text:
        return NormalizedQuery(
            crop=None,
            symptoms=[],
            original_text="",
            language="unknown"
        )

    text_lower = text.lower()

    # -------------------------
    # Detect language
    # -------------------------

    lang = detect_language(text)

    # -------------------------
    # Detect crop
    # -------------------------

    detected_crop = None

    for crop_keyword, crop_name in CROP_MAP.items():

        pattern = (
            r"\b" + re.escape(crop_keyword) + r"\b"
            if crop_keyword.isalnum()
            else re.escape(crop_keyword)
        )

        if re.search(pattern, text_lower):
            detected_crop = crop_name
            break

    # -------------------------
    # Detect symptoms
    # -------------------------

    detected_symptoms = []
    matched_keywords = []

    for keyword, mapped in SYMPTOM_MAP.items():

        pattern = (
            r"\b" + re.escape(keyword) + r"\b"
            if keyword.isalnum()
            else re.escape(keyword)
        )

        if re.search(pattern, text_lower):

            if mapped not in detected_symptoms:
                detected_symptoms.append(mapped)

            matched_keywords.append(keyword)

    # -------------------------
    # Unknown symptoms
    # -------------------------

    cleaned = text_lower

    for crop_keyword in CROP_MAP.keys():

        pattern = (
            r"\b" + re.escape(crop_keyword) + r"\b"
            if crop_keyword.isalnum()
            else re.escape(crop_keyword)
        )

        cleaned = re.sub(pattern, " ", cleaned)

    for keyword in matched_keywords:

        pattern = (
            r"\b" + re.escape(keyword) + r"\b"
            if keyword.isalnum()
            else re.escape(keyword)
        )

        cleaned = re.sub(pattern, " ", cleaned)

    tokens = []

    for word in cleaned.split():

        word = word.strip(".,?!;:\"'()[]{}*-_/\\").lower()

        if (
            word
            and word not in FILLER_WORDS
            and not word.isdigit()
        ):
            tokens.append(word)

    if tokens:

        unknown = " ".join(tokens)

        if unknown not in detected_symptoms:
            detected_symptoms.append(unknown)

    # -------------------------
    # Logging
    # -------------------------

    log(
        "NORMALIZER",
        f"Crop={detected_crop}, "
        f"Symptoms={detected_symptoms}, "
        f"Language={lang}"
    )

    # -------------------------
    # Return
    # -------------------------

    return NormalizedQuery(
        crop=detected_crop,
        symptoms=detected_symptoms,
        original_text=text,
        language=lang
    )
