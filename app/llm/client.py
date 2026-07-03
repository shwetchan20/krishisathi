import os

from openai import OpenAI

from app.llm.prompt import build_prompt
from app.utils.logger import log


# ----------------------------------------------------
# Configuration
# ----------------------------------------------------

MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "deepseek/deepseek-chat-v3-0324:free"
)

_client = None


# ----------------------------------------------------
# Client
# ----------------------------------------------------

def get_client():

    global _client

    if _client is not None:
        return _client

    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        raise RuntimeError(
            "OPENROUTER_API_KEY environment variable is not set."
        )

    _client = OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        timeout=60,
        default_headers={
            "HTTP-Referer": "https://krishisathi.local",
            "X-Title": "KrishiSathi"
        }
    )

    return _client


# ----------------------------------------------------
# LLM Generation
# ----------------------------------------------------

def generate_advice(data: dict) -> str:

    prompt = build_prompt(data)

    try:

        client = get_client()

        response = client.chat.completions.create(

            model=MODEL,

            messages=[

                {
                    "role": "system",
                    "content": (
                        "You are KrishiSathi AI.\n"
                        "You are NOT allowed to diagnose diseases.\n"
                        "Only explain the disease already predicted by the "
                        "classifier and validated by retrieval.\n"
                        "Never invent symptoms, remedies or weather."
                    )
                },

                {
                    "role": "user",
                    "content": prompt
                }

            ],

            temperature=0.2,
            max_tokens=700

        )

        answer = response.choices[0].message.content.strip()

        log(
            "LLM",
            "Advisory generated successfully."
        )

        return answer

    except Exception as e:

        log(
            "LLM",
            f"Generation failed: {e}"
        )

        return (
            "Unable to generate advisory at this time. "
            "Please try again after a few moments."
        )