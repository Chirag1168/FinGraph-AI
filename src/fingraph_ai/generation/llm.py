
import os
import requests
from dotenv import load_dotenv

load_dotenv()

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL_NAME = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")


def generate_response(prompt: str, system_prompt: str = None) -> str:
    """
    Generate a response using Groq's hosted LLM.
    """

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError("GROQ_API_KEY not found in .env file.")

    messages = []

    if system_prompt:
        messages.append({
            "role": "system",
            "content": system_prompt
        })

    messages.append({
        "role": "user",
        "content": prompt
    })

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False,
        "reasoning_format": "hidden"
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(
            GROQ_URL,
            headers=headers,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        answer = result["choices"][0]["message"]["content"]

        if not answer:
            raise RuntimeError("Groq returned an empty response.")

        return answer.strip()

    except requests.exceptions.HTTPError as exc:
        raise RuntimeError(
            f"Groq API error: {exc.response.status_code} - "
            f"{exc.response.text[:500]}"
        ) from exc

    except requests.exceptions.RequestException as exc:
        raise RuntimeError(
            f"Could not connect to Groq API: {exc}"
        ) from exc
