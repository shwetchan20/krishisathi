import gradio as gr

from app.pipeline import run_pipeline

from app.models.pipeline import PipelineInput

from app.ui.themes import get_theme
from app.ui.components import (
    header,
    input_panel,
    disease_card,
    weather_card,
    market_card,
    advisory_card,
    audio_player,
)

from app.ui.formatter import format_output


# --------------------------------------------------
# Main prediction function
# --------------------------------------------------


def predict(image, audio, symptom, city):

    pipeline_input = PipelineInput(
        image_path=image,
        audio_path=audio,
        symptom_text=symptom,
    )

    result = run_pipeline(pipeline_input)

    return format_output(result)


# --------------------------------------------------
# Gradio UI
# --------------------------------------------------


with gr.Blocks(
    theme=get_theme(),
    title="KrishiSathi AI",
    fill_height=True,
) as demo:

    header()

    with gr.Row():

        # -------------------------
        # LEFT PANEL
        # -------------------------

        with gr.Column(scale=1):

            (
                image,
                audio,
                symptom,
                city,
                analyze,
            ) = input_panel()

        # -------------------------
        # RIGHT PANEL
        # -------------------------

        with gr.Column(scale=2):

            disease = disease_card()

            weather = weather_card()

            market = market_card()

            advisory = advisory_card()

            audio_output = audio_player()

    analyze.click(

        fn=predict,

        inputs=[
            image,
            audio,
            symptom,
            city,
        ],

        outputs=[

            disease,

            weather,

            market,

            advisory,

            audio_output,

        ],

        show_progress=True,

    )

    gr.Examples(

        examples=[

            [
                "sample.jpg",
                None,
                "Yellow spots on tomato leaves",
                "Delhi",
            ],

            [
                "sample2.jpg",
                None,
                "Leaves are curling",
                "Pune",
            ],

        ],

        inputs=[
            image,
            audio,
            symptom,
            city,
        ],

    )

    gr.Markdown(
        """
---

### 🌱 KrishiSathi AI

Built using

- 🎤 Faster Whisper
- 🌿 PlantVillage Swin Transformer
- 📚 FAISS RAG
- 🌦 Open-Meteo Weather
- 💰 Market Intelligence
- 🤖 OpenRouter LLM
- 🔊 Piper TTS
"""
    )


if __name__ == "__main__":

    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
    )