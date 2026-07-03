import os

from app.vision.classifier import predict


def analyze(image_path):
    """
    Analyze a crop image using the local PlantVillage classifier.

    Returns:
    {
        "success": bool,
        "confidence_level": "...",
        "best_prediction": {...},
        "predictions": [...]
    }
    """

    print("===== ANALYZE START =====")
    print("Image path:", image_path)

    if not image_path:
        return {
            "success": False,
            "error": "No image provided."
        }

    if not os.path.exists(image_path):
        return {
            "success": False,
            "error": f"Image not found: {image_path}"
        }

    try:

        result = predict(image_path)

        print("===== CLASSIFIER OUTPUT =====")
        print(result)

        return {
            "success": True,
            **result
        }

    except Exception as e:

        print("===== ANALYZE FAILED =====")
        print(e)

        return {
            "success": False,
            "error": str(e)
        }


if __name__ == "__main__":

    result = analyze("sample_image.jpg")

    from pprint import pprint
    pprint(result)