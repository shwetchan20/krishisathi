from app.pipeline import run_pipeline
from app.models.pipeline import PipelineInput

result = run_pipeline(
    PipelineInput(
        audio_path=r"E:\Krishisathi\app\speech\myvoice.wav",
        image_path=r"E:\Krishisathi\app\vision\sample_pic.jpg"
    )
)

print(result)