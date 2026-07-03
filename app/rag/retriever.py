import json
import numpy as np
import faiss

from app.models.disease import Disease, NormalizedQuery
from app.rag.embedder import embed
from app.rag.indexer import (
    INDEX_PATH,
    METADATA_PATH,
    build_index,
)


class DiseaseRetriever:

    def __init__(self):

        self.index = None

        self.metadata = None

    # -----------------------------------------------------

    def _ensure_loaded(self):

        if not INDEX_PATH.exists() or not METADATA_PATH.exists():

            print("Building FAISS index...")

            build_index()

        if self.index is None:

            self.index = faiss.read_index(str(INDEX_PATH))

        if self.metadata is None:

            with open(

                METADATA_PATH,

                "r",

                encoding="utf-8"

            ) as f:

                self.metadata = json.load(f)

    # -----------------------------------------------------
    # Exact retrieval
    # -----------------------------------------------------

    def retrieve_by_label(self, label: str):

        self._ensure_loaded()

        if not label:

            return None

        normalized = (

            label

            .lower()

            .replace("_", " ")

            .replace("-", " ")

            .strip()

        )

        for item in self.metadata:

            crop = item["crop"].lower()

            disease = item["disease"].lower()

            full = f"{crop} {disease}"

            if (

                normalized in full

                or disease in normalized

                or normalized in disease

            ):

                return {

                    "needs_clarification": False,

                    "message": "",

                    "results": [

                        {

                            "disease": Disease(**item),

                            "score": 1.000,

                            "confidence": "high"

                        }

                    ]

                }

        return None

    # -----------------------------------------------------
    # Semantic Retrieval
    # -----------------------------------------------------

    def retrieve(

        self,

        query: NormalizedQuery,

        top_k=3

    ):

        self._ensure_loaded()

        if not query.symptoms:

            return {

                "needs_clarification": True,

                "message": "Please describe the visible symptoms.",

                "results": []

            }

        crop = query.crop or ""

        symptoms = "\n".join(query.symptoms)

        text = f"""

Crop:
{crop}

Symptoms:
{symptoms}

"""

        embedding = embed([text])

        embedding = np.asarray(

            embedding,

            dtype="float32"

        )

        distances, indices = self.index.search(

            embedding,

            top_k

        )

        retrieved = []

        for rank, idx in enumerate(indices[0]):

            if idx == -1:

                continue

            distance = float(

                distances[0][rank]

            )

            score = round(

                1 / (1 + distance),

                3

            )

            if score >= 0.85:

                confidence = "high"

            elif score >= 0.65:

                confidence = "medium"

            else:

                confidence = "low"

            retrieved.append(

                {

                    "disease": Disease(

                        **self.metadata[idx]

                    ),

                    "score": score,

                    "confidence": confidence

                }

            )

        return {

            "needs_clarification": False,

            "message": "",

            "results": retrieved

        }


# ---------------------------------------------------------

_retriever = DiseaseRetriever()


def retrieve_exact(label):

    return _retriever.retrieve_by_label(label)


def retrieve_diseases(

    normalized_query,

    top_k=3

):

    return _retriever.retrieve(

        normalized_query,

        top_k

    )