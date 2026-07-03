from app.models.pipeline import PipelineInput, PipelineContext

from app.speech.stt import transcribe
from app.speech.tts import synthesize

from app.language.normalizer import normalize_query
from app.vision.classifier import predict

from app.agents.disease_agent import DiseaseAgent
from app.agents.weather_agent import weather_agent
from app.agents.market_agent import market_agent

from app.llm import generate_advice

from app.utils.logger import log


def run_pipeline(inp: PipelineInput):

    ctx = PipelineContext()

    # --------------------------------------------------
    # 1. Speech
    # --------------------------------------------------

    if inp.audio_path:

        stt = transcribe(inp.audio_path)
        ctx.transcription = stt["text"]

    elif inp.symptom_text:

        ctx.transcription = inp.symptom_text

    else:

        ctx.transcription = ""

    # --------------------------------------------------
    # 2. Normalize
    # --------------------------------------------------

    ctx.normalized_query = normalize_query(
        ctx.transcription
    )

    # --------------------------------------------------
    # 3. Vision Classifier
    # --------------------------------------------------

    if inp.image_path:

        vision = predict(inp.image_path)

        ctx.vision_result = vision

        if vision.get("success", True):

            ctx.predicted_disease = vision["best_prediction"]["label"]

            ctx.classifier_confidence = vision["best_prediction"]["confidence"]

            ctx.top_predictions = vision["predictions"]

    # --------------------------------------------------
    # 4. Disease Agent
    # --------------------------------------------------

    disease_agent = DiseaseAgent()

    disease_result = disease_agent.run(ctx)

    ctx.rag_result = disease_result

    # --------------------------------------------------
    # 5. Weather Agent
    # --------------------------------------------------

    ctx.weather_result = weather_agent.get_weather()

    # --------------------------------------------------
    # 6. Market Agent
    # --------------------------------------------------

    crop = (
        disease_result.get("crop")
        or ctx.normalized_query.crop
        or "Tomato"
    )

    ctx.market_result = market_agent.get_price(crop)

    # --------------------------------------------------
    # 7. LLM
    # --------------------------------------------------

    llm_input = {

        "crop": crop,

        "predicted_disease":
            disease_result.get("predicted_disease"),

        "vision_confidence":
            ctx.classifier_confidence,

        "top_predictions":
            ctx.top_predictions,

        "symptoms":
            disease_result.get("symptoms_used"),

        "retrieved_disease":
            disease_result.get("predicted_disease"),

        "organic_remedies":
            disease_result.get("organic_remedies"),

        "prevention":
            disease_result.get("prevention"),

        **ctx.weather_result,

        "market_price":
            ctx.market_result.get("price"),

        "market_unit":
            ctx.market_result.get("unit")

    }

    ctx.llm_response = generate_advice(llm_input)

    # --------------------------------------------------
    # 8. Piper TTS
    # --------------------------------------------------

    audio_response = synthesize(ctx.llm_response)

    log(
        "PIPELINE",
        "Pipeline completed successfully."
    )

    # --------------------------------------------------
    # Final Response
    # --------------------------------------------------

    return {

        "transcription":
            ctx.transcription,

        "normalized_query":
            ctx.normalized_query,

        "vision":
            getattr(ctx, "vision_result", None),

        "disease":
            disease_result,

        "weather":
            ctx.weather_result,

        "market":
            ctx.market_result,

        "advisory":
            ctx.llm_response,

        "audio":
            audio_response

    }