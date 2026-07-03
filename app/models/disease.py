from typing import List, Optional

from pydantic import BaseModel, Field


class Disease(BaseModel):
    """
    Disease entry stored in the JSON knowledge base.
    """

    crop: str
    disease: str

    symptoms: List[str] = Field(default_factory=list)

    organic_remedies: List[str] = Field(default_factory=list)

    prevention: List[str] = Field(default_factory=list)


class NormalizedQuery(BaseModel):
    """
    Output of the language normalization module.
    """

    crop: Optional[str] = None

    symptoms: List[str] = Field(default_factory=list)

    original_text: str = ""

    language: str = "en"