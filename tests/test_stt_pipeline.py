import sys
import wave
import struct
from pathlib import Path

# Reconfigure stdout to use UTF-8 to prevent unicode print issues on Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Add project root to sys.path
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from app.agents.disease_agent import run_pipeline
from app.ui.formatter import format_text_report


def create_dummy_wav(path, duration=1.0, rate=16000):
    """
    Creates a tiny silent WAV file for testing Whisper.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), 'wb') as wf:
        wf.setnchannels(1)     # Mono
        wf.setsampwidth(2)      # 16-bit (2 bytes)
        wf.setframerate(rate)   # 16kHz
        # Write silence
        num_frames = int(duration * rate)
        for _ in range(num_frames):
            wf.writeframesraw(struct.pack('<h', 0))
    print(f"Created dummy audio: {path}")


def test_stt_pipeline():
    print("=== Running STT + Normalizer + Retriever Pipeline Tests ===")
    
    # Test Case 1: Valid query (mock fallback since no file provided)
    print("\nTest Case 1: Transcribing mock query (no file provided)...")
    res1 = run_pipeline(None)
    res1_str = format_text_report(res1)
    print("Pipeline Output:")
    print(res1_str)
    assert "Early Blight" in res1_str, "Failed to match Early Blight on valid mock query"
    
    # Test Case 2: Missing information / Silent audio (real STT execution)
    dummy_wav_path = project_root / "tests" / "dummy_silence.wav"
    create_dummy_wav(dummy_wav_path)
    
    try:
        print("\nTest Case 2: Transcribing silent audio (Real Whisper execution)...")
        res2 = run_pipeline(str(dummy_wav_path))
        res2_str = format_text_report(res2)
        print("Pipeline Output:")
        print(res2_str)
        assert res2["needs_clarification"] is True, f"Failed clarification handling, got needs_clarification={res2['needs_clarification']}"
        assert "Please tell me the crop and symptoms" in res2_str, f"Failed clarification message, got: {res2_str}"
        print("\nAll pipeline integration tests passed!")
    finally:
        # Clean up dummy audio file
        if dummy_wav_path.exists():
            dummy_wav_path.unlink()


if __name__ == "__main__":
    test_stt_pipeline()
