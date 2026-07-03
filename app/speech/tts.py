import wave
from pathlib import Path

from piper import PiperVoice

from app.utils.logger import log


# --------------------------------------------------
# Configuration
# --------------------------------------------------

MODEL_DIR = Path("models")

VOICE_MODEL = MODEL_DIR / "en_US-lessac-medium.onnx"

OUTPUT_DIR = Path("outputs")

OUTPUT_DIR.mkdir(exist_ok=True)

_voice = None


# --------------------------------------------------
# Load Piper once
# --------------------------------------------------

def get_voice():

    global _voice

    if _voice is None:

        log(
            "TTS",
            "Loading Piper voice..."
        )

        _voice = PiperVoice.load(
            str(VOICE_MODEL)
        )

        log(
            "TTS",
            "Voice loaded."
        )

    return _voice


# --------------------------------------------------
# Text → Speech
# --------------------------------------------------

def synthesize(
    text: str,
    filename: str = "response.wav"
):

    if not text:

        return None

    voice = get_voice()

    output_path = OUTPUT_DIR / filename

    with wave.open(
        str(output_path),
        "wb"
    ) as wav_file:

        voice.synthesize(
            text,
            wav_file
        )

    log(
        "TTS",
        f"Speech saved to {output_path}"
    )

    return str(output_path)