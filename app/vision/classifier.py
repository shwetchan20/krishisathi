import torch
from PIL import Image
from transformers import (
    AutoImageProcessor,
    AutoModelForImageClassification,
)

# Hugging Face model
MODEL_NAME = "surgeonwz/plant-village"

processor = None
model = None


def load_model():
    """
    Lazy-load the PlantVillage classifier.
    Downloads automatically on first run.
    """
    global processor
    global model

    if model is None:
        print("Loading PlantVillage Swin Transformer...")

        processor = AutoImageProcessor.from_pretrained(
            MODEL_NAME,
            use_fast=True
        )

        model = AutoModelForImageClassification.from_pretrained(
            MODEL_NAME
        )

        model.eval()

        print("Model Loaded Successfully.")

    return processor, model


def predict(image_path, top_k=3):
    """
    Predict plant disease from an image.

    Returns:
    {
        "confidence_level": "...",
        "best_prediction": {...},
        "predictions": [...]
    }
    """

    processor, model = load_model()

    image = Image.open(image_path).convert("RGB")

    inputs = processor(
        images=image,
        return_tensors="pt"
    )

    with torch.no_grad():
        outputs = model(**inputs)

    probabilities = torch.nn.functional.softmax(
        outputs.logits,
        dim=-1
    )

    top_probs, top_indices = torch.topk(
        probabilities,
        k=top_k,
        dim=-1
    )

    predictions = []

    for prob, idx in zip(top_probs[0], top_indices[0]):

        label = model.config.id2label[idx.item()]

        parts = label.split("___")

        if len(parts) == 2:
            crop = parts[0].replace("_", " ")
            disease = parts[1].replace("_", " ")
        else:
            crop = "Unknown"
            disease = label.replace("_", " ")

        predictions.append({
            "crop": crop,
            "disease": disease,
            "label": label,
            "confidence": round(float(prob), 4)
        })

    best = predictions[0]

    if best["confidence"] >= 0.80:
        confidence_level = "high"
    elif best["confidence"] >= 0.50:
        confidence_level = "medium"
    else:
        confidence_level = "low"

    return {
        "confidence_level": confidence_level,
        "best_prediction": best,
        "predictions": predictions
    }


if __name__ == "__main__":

    result = predict("sample_image.jpg")

    from pprint import pprint
    pprint(result)