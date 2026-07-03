import os
from faster_whisper import WhisperModel
from app.utils.logger import log  # Imported your custom logger

_model = None


def get_model():
    """
    Lazy-load the WhisperModel to avoid heavy imports.
    Uses 'small' model on CPU with 'int8' quantization.
    """
    global _model
    if _model is None:
        log("STT", "Loading Whisper model")  # Integrated logger here
        log("STT", "Loading Whisper Model ('small' on CPU)...")
        _model = WhisperModel("small", device="cpu", compute_type="int8")
        log("STT", "Whisper Model loaded successfully.")
    return _model


def transcribe(audio_path):
    """
    Transcribes audio to original text and detects the language.
    """

    if not audio_path:
        return {
            "text": "",
            "language": "unknown"
        }

    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found at: {audio_path}")

    log("STT", f"Current working directory: {os.getcwd()}")
    log("STT", f"Audio exists: {os.path.exists(audio_path)}")
    log("STT", f"Audio path: {audio_path}")

    model = get_model()

    segments, info = model.transcribe(
        audio_path,
        beam_size=5
        vad_filter=True,
        language=None
    )

    text_parts = []

    for segment in segments:
        text_parts.append(segment.text)

    full_text = " ".join(text_parts).strip()

    log("STT", f"text='{full_text}'")
    log("STT", f"language='{info.language}'")

    return {
        "text": full_text,
        "language": info.language
    }