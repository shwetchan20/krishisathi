import sys
import wave
import struct
from pathlib import Path
from PIL import Image

# Reconfigure stdout to use UTF-8 to prevent unicode print issues on Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Add project root to sys.path
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from app.agents.disease_agent import run_pipeline
from app.models.pipeline import PipelineInput
from app.ui.formatter import format_text_report


def create_dummy_wav(path, duration=0.5, rate=16000):
    with wave.open(str(path), 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        # Write silence
        num_frames = int(duration * rate)
        for _ in range(num_frames):
            wf.writeframesraw(struct.pack('<h', 0))


def create_dummy_jpg(path):
    img = Image.new("RGB", (100, 100), color="green")
    img.save(str(path))


def test_multimodal_pipeline():
    print("=== Running Multimodal Pipeline Integration Test ===")
    
    # 1. Setup paths
    voice_path = project_root / "tests" / "test_voice.wav"
    image_path = project_root / "tests" / "test_leaf.jpg"
    
    # Generate mock inputs
    create_dummy_wav(voice_path)
    create_dummy_jpg(image_path)
    
    try:
        # Create formalized PipelineInput
        pipeline_in = PipelineInput(
            audio_path=str(voice_path),
            image_path=str(image_path)
        )
        
        # 2. Run the pipeline
        res = run_pipeline(pipeline_in)
        response_str = format_text_report(res)
        print("\nPipeline Response:")
        print(response_str)
        
        # 3. Assertions
        assert isinstance(res, dict), "Pipeline output must be a dictionary"
        assert res["needs_clarification"] is False, "Pipeline unexpectedly requested clarification"
        assert len(response_str) > 20, f"Response too short: '{response_str}'"
        
        assert "Possible Disease" in response_str, "Response must contain 'Possible Disease'"
        
        # Ensure at least one of our 10 database diseases is returned in the response
        all_diseases = [
            "Early Blight", "Late Blight", "Septoria Leaf Spot",
            "Leaf Curl Virus", "Whitefly", "Aphids",
            "Rust", "Yellow Mosaic",
            "Blast", "Brown Spot"
        ]
        assert any(d in response_str for d in all_diseases), f"Expected database disease in response, got: {response_str}"
        
        print("\nMultimodal pipeline test passed successfully!")
    finally:
        # Clean up test artifacts
        if voice_path.exists():
            voice_path.unlink()
        if image_path.exists():
            image_path.unlink()


if __name__ == "__main__":
    test_multimodal_pipeline()
