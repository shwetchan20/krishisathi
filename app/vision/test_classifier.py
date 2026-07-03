from pathlib import Path
import sys

project_root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(project_root))

from app.vision.classifier import predict

result = predict(
    r"E:\Krishisathi\app\vision\sample_pic.jpg"
)

print(result)