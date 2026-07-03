from typing import List, Optional, Dict, Any

from pydantic import BaseModel, Field

from app.models.disease import NormalizedQuery


class PipelineInput(BaseModel):
    """
    Input received from the UI.
    """

    audio_path: Optional[str] = None
    image_path: Optional[str] = None
    symptom_text: Optional[str] = None


class PipelineContext(BaseModel):
    """
    Shared context passed between all pipeline modules.
    """

    # -------------------------
    # STT
    # -------------------------

    transcription: str = ""

    # -------------------------
    # NLP
    # -------------------------

    normalized_query: Optional[NormalizedQuery] = None

    # -------------------------
    # Vision
    # -------------------------

    vision_result: Dict[str, Any] = Field(default_factory=dict)

    predicted_disease: Optional[str] = None

    classifier_confidence: float = 0.0

    top_predictions: List[Dict[str, Any]] = Field(default_factory=list)

    # -------------------------
    # Symptom Fusion
    # -------------------------

    fused_symptoms: List[str] = Field(default_factory=list)

    # -------------------------
    # Disease Agent / RAG
    # -------------------------

    rag_result: Dict[str, Any] = Field(default_factory=dict)

    # -------------------------
    # Weather
    # -------------------------

    weather_result: Dict[str, Any] = Field(default_factory=dict)

    # -------------------------
    # Market
    # -------------------------

    market_result: Dict[str, Any] = Field(default_factory=dict)

    # -------------------------
    # LLM
    # -------------------------

    llm_response: Optional[str] = None

    # -------------------------
    # TTS
    # -------------------------

    audio_response: Optional[str] = None