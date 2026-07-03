from typing import Dict, Any

from app.rag.retriever import (
    retrieve_diseases,
    retrieve_exact
)

from app.models.disease import Disease
from app.explain.reasoning import (
    generate_matched_reasons,
    generate_next_steps
)


class DiseaseAgent:
    """
    Disease Agent

    Responsibilities
    ----------------
    1. Fuse speech + vision
    2. Decide which signal to trust
    3. Retrieve disease knowledge
    4. Produce explainable output
    """

    def run(self, pipeline_ctx) -> Dict[str, Any]:

        query = pipeline_ctx.normalized_query

        speech_symptoms = query.symptoms if query else []

        crop = query.crop if query else None

        vision = pipeline_ctx.vision_result

        fused = pipeline_ctx.fused_symptoms

        # --------------------------------------------------
        # Vision Prediction
        # --------------------------------------------------

        predicted = None
        classifier_confidence = 0.0

        if vision:

            predicted = vision["best_prediction"]["disease"]

            classifier_confidence = vision["best_prediction"]["confidence"]

        # --------------------------------------------------
        # Decide information source
        # --------------------------------------------------

        if classifier_confidence >= 0.80:

            decision_source = "vision"

        elif classifier_confidence >= 0.55:

            decision_source = "fusion"

        else:

            decision_source = "speech"

        # --------------------------------------------------
        # Retrieve Disease
        # --------------------------------------------------

        if decision_source == "vision":

            retrieval = retrieve_exact(predicted)

        else:

            retrieval = retrieve_diseases(
                query,
                top_k=3
            )

        # --------------------------------------------------
        # Clarification
        # --------------------------------------------------

        if retrieval["needs_clarification"]:

            return {

                "status": "clarification",

                "decision_source": decision_source,

                "message": retrieval["message"],

                "next_steps": generate_next_steps("low")

            }

        results = retrieval["results"]

        if not results:

            return {

                "status": "no_match",

                "decision_source": decision_source,

                "message": "Unable to identify disease.",

                "next_steps": generate_next_steps("low")

            }

        # --------------------------------------------------
        # Top Match
        # --------------------------------------------------

        best = results[0]

        disease: Disease = best["disease"]

        score = best["score"]

        confidence = best["confidence"]

        # --------------------------------------------------
        # Fusion Check
        # --------------------------------------------------

        disagreement = False

        if decision_source == "fusion":

            classifier_name = predicted.lower()

            rag_name = disease.disease.lower()

            if classifier_name not in rag_name and rag_name not in classifier_name:

                disagreement = True

        # --------------------------------------------------
        # Override confidence
        # --------------------------------------------------

        if classifier_confidence >= 0.90:

            confidence = "high"

        elif classifier_confidence >= 0.70:

            confidence = "medium"

        # --------------------------------------------------
        # Explainability
        # --------------------------------------------------

        matched = generate_matched_reasons(

            crop,

            fused

        )

        steps = generate_next_steps(confidence)

        # --------------------------------------------------
        # Ask clarification if disagreement
        # --------------------------------------------------

        if disagreement:

            return {

                "status": "clarification",

                "decision_source": decision_source,

                "message": (
                    "Image prediction and symptoms do not match. "
                    "Please upload another clear image."
                ),

                "confidence": "low",

                "top_candidates": [

                    {

                        "disease": r["disease"].disease,

                        "score": r["score"],

                        "confidence": r["confidence"]

                    }

                    for r in results

                ]

            }

        # --------------------------------------------------
        # Success
        # --------------------------------------------------

        return {

            "status": "success",

            "decision_source": decision_source,

            "crop": crop,

            "predicted_disease": disease.disease,

            "classifier_prediction": predicted,

            "classifier_confidence": classifier_confidence,

            "retrieval_score": score,

            "confidence": confidence,

            "symptoms_used": fused,

            "organic_remedies": disease.organic_remedies,

            "prevention": disease.prevention,

            "matched_reasons": matched,

            "next_steps": steps,

            "top_candidates": [

                {

                    "disease": r["disease"].disease,

                    "score": r["score"],

                    "confidence": r["confidence"]

                }

                for r in results

            ]

        }