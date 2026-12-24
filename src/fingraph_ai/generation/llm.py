
import os
import requests
from dotenv import load_dotenv

load_dotenv()

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL_NAME = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")


def _get_api_key() -> str:
    """Retrieve the Groq API key."""
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError("GROQ_API_KEY not found in .env file.")

    return api_key


def _send_request(payload: dict) -> dict:
    """Send a request to the Groq Chat Completions API."""

    headers = {
        "Authorization": f"Bearer {_get_api_key()}",
        "Content-Type": "application/json",
    }

    try:
        response = requests.post(
            GROQ_URL,
            headers=headers,
            json=payload,
            timeout=120,
        )

        response.raise_for_status()
        return response.json()

    except requests.exceptions.HTTPError as exc:
        raise RuntimeError(
            f"Groq API error: {exc.response.status_code} - "
            f"{exc.response.text[:500]}"
        ) from exc

    except requests.exceptions.RequestException as exc:
        raise RuntimeError(
            f"Could not connect to Groq API: {exc}"
        ) from exc


def generate_response(
    prompt: str,
    system_prompt: str = None,
) -> str:
    """
    Generate a normal text response using Groq.
    """

    messages = []

    if system_prompt:
        messages.append({
            "role": "system",
            "content": system_prompt,
        })

    messages.append({
        "role": "user",
        "content": prompt,
    })

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False,
        "reasoning_format": "hidden",
    }

    result = _send_request(payload)

    answer = result["choices"][0]["message"]["content"]

    if not answer:
        raise RuntimeError("Groq returned an empty response.")

    return answer.strip()


def generate_tool_call(
    prompt: str,
    tools: list,
    system_prompt: str = None,
) -> dict:
    """
    Ask Groq to select an approved tool and provide its arguments.

    This function does not execute the selected tool.
    """

    if not tools:
        raise ValueError("At least one tool definition is required.")

    messages = []

    if system_prompt:
        messages.append({
            "role": "system",
            "content": system_prompt,
        })

    messages.append({
        "role": "user",
        "content": prompt,
    })

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "tools": tools,
        "tool_choice": "auto",
        "stream": False,
        "reasoning_format": "hidden",
    }

    result = _send_request(payload)

    message = result["choices"][0]["message"]

    return {
        "content": message.get("content"),
        "tool_calls": message.get("tool_calls") or [],
    }
