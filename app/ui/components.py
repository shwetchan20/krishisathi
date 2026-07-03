import gradio as gr


def header():
    gr.Markdown(
        """
# 🌱 KrishiSathi AI

### Intelligent Crop Disease Detection & Farmer Advisory

Upload a crop image, record your voice or type symptoms, and receive:
- 🌿 Disease Detection
- 🌦 Live Weather
- 💰 Market Price
- 🤖 AI Advisory
- 🔊 Voice Response
"""
    )


def input_panel():

    with gr.Group():

        image = gr.Image(
            type="filepath",
            label="📷 Upload Crop Image",
            height=320
        )

        audio = gr.Audio(
            sources=["microphone", "upload"],
            type="filepath",
            label="🎤 Record Voice"
        )

        symptom = gr.Textbox(
            label="📝 Symptoms (Optional)",
            placeholder="Example: Yellow spots on tomato leaves..."
        )

        location = gr.Textbox(
            label="📍 City (Optional)",
            placeholder="Leave blank to use automatic location"
        )

        analyze = gr.Button(
            "🔍 Analyze Crop",
            variant="primary",
            size="lg"
        )

    return image, audio, symptom, location, analyze


def disease_card():

    return gr.Markdown(
        value="### 🌿 Disease Prediction\nWaiting...",
        label="Disease"
    )


def weather_card():

    return gr.Markdown(
        value="### 🌦 Weather\nWaiting...",
        label="Weather"
    )


def market_card():

    return gr.Markdown(
        value="### 💰 Market\nWaiting...",
        label="Market"
    )


def advisory_card():

    return gr.Markdown(
        value="### 🤖 AI Advisory\nWaiting...",
        label="Advisory"
    )


def audio_player():

    return gr.Audio(
        label="🔊 Advisory Audio",
        interactive=False
    )