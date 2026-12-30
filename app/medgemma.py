
import os
import requests

OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434"
)

MODEL = os.getenv("OLLAMA_MODEL", "medgemma:latest")


def check_model():
    """Check whether the MedGemma model is available."""

    response = requests.get(
        f"{OLLAMA_URL}/api/tags",
        timeout=10
    )

    response.raise_for_status()

    models = response.json().get("models", [])

    return any(
        model.get("name") == MODEL
        for model in models
    )



def generate_response(question: str, context: str = ""):
    """Generate an educational answer using retrieved context."""

    system_prompt = """
You are an AI assistant for healthcare education.

Use the supplied reference material to answer questions.

Rules:
- Base your answer on information supported by the references.
- Do not invent medical facts or citations.
- Do not generate source filenames or source citations.
- If the references do not contain the answer, say so clearly.
- Do not provide definitive diagnoses or prescribe medication.
- Encourage consultation with qualified healthcare professionals.
- This application is for educational and research purposes only.
"""

    user_prompt = f"""
REFERENCE MATERIAL:

{context if context else "No relevant reference material was found."}

QUESTION:

{question}

Provide a clear, concise answer using the supplied reference material.
"""

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        "stream": False,
        "keep_alive": "1m"
    }

    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/chat",
            json=payload,
            timeout=180
        )

        response.raise_for_status()

        result = response.json()

        return {
            "model": result.get("model"),
            "response": result.get("message", {}).get("content", ""),
            "done": result.get("done", False),
            "total_duration": result.get("total_duration"),
            "eval_count": result.get("eval_count")
        }

    except requests.Timeout:
        raise RuntimeError("MedGemma request timed out.")

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to communicate with Ollama: {error}"
        )
