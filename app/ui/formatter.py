from typing import Dict


def format_output(result: Dict):
    """
    Converts pipeline output into Markdown cards for Gradio.
    """

    # ---------------------------
    # Disease
    # ---------------------------

    disease = result.get("disease", {})

    disease_md = f"""
## 🌿 Disease Prediction

**Disease:** {disease.get("predicted_disease", "Unknown")}

**Confidence:** {disease.get("confidence", "Unknown")}

**Matched Symptoms**

{", ".join(disease.get("symptoms_used", [])) or "Not Available"}

---

### 🌱 Organic Remedies

"""

    remedies = disease.get("organic_remedies", [])

    if remedies:
        for r in remedies:
            disease_md += f"- {r}\n"
    else:
        disease_md += "- No remedies available.\n"

    disease_md += "\n### 🛡 Prevention\n"

    prevention = disease.get("prevention", [])

    if prevention:
        for p in prevention:
            disease_md += f"- {p}\n"
    else:
        disease_md += "- No prevention tips available.\n"

    # ---------------------------
    # Weather
    # ---------------------------

    weather = result.get("weather", {})

    weather_md = f"""
## 🌦 Weather

📍 **Location:** {weather.get("source", "Unknown")}

🌡 **Temperature:** {weather.get("temperature", "--")} °C

💧 **Humidity:** {weather.get("humidity", "--")} %

🌧 **Rainfall:** {weather.get("rainfall", "--")} mm

💨 **Wind Speed:** {weather.get("wind_speed", "--")} km/h

⚠ **Disease Risk:** {weather.get("disease_risk", "--")}
"""

    # ---------------------------
    # Market
    # ---------------------------

    market = result.get("market", {})

    market_md = f"""
## 💰 Market Price

**Crop:** {market.get("crop", "--")}

**City:** {market.get("city", "--")}

**Price:** ₹{market.get("price", "--")} {market.get("unit", "")}
"""

    # ---------------------------
    # Advisory
    # ---------------------------

    advisory_md = f"""
## 🤖 AI Advisory

{result.get("advisory", "No advisory generated.")}
"""

    # ---------------------------
    # Audio
    # ---------------------------

    audio = result.get("audio")

    return (
        disease_md,
        weather_md,
        market_md,
        advisory_md,
        audio,
    )