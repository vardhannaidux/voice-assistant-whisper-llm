"""Calls to Groq: Whisper for speech-to-text and an LLM for replies."""

import logging

import httpx

from app.config import GROQ_API_KEY, LLM_MODEL, WHISPER_MODEL

logger = logging.getLogger("uvicorn.error")

SYSTEM_PROMPT = (
    "You are a friendly voice assistant. Your reply is read aloud, so use one to three "
    "short, natural sentences with no markdown, lists, emojis or links. "
    "Always reply in the language of the user's latest message."
)

client = httpx.Client(base_url="https://api.groq.com/openai/v1", timeout=60)


class GroqError(Exception):
    """A Groq problem with a message that is safe to show to the user."""

    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


def post(path: str, **kwargs) -> dict:
    if not GROQ_API_KEY:
        raise GroqError(503, "GROQ_API_KEY is not set on the server.")
    try:
        response = client.post(
            path, headers={"Authorization": f"Bearer {GROQ_API_KEY}"}, **kwargs
        )
    except httpx.HTTPError as error:
        logger.error("Groq request failed: %r", error)
        raise GroqError(502, "Could not reach the AI service. Please try again.")

    if response.is_success:
        return response.json()

    logger.error("Groq returned %s: %s", response.status_code, response.text[:500])
    if response.status_code == 401:
        raise GroqError(503, "The server's GROQ_API_KEY is not valid.")
    if response.status_code == 429:
        raise GroqError(429, "The AI service is busy. Please wait a moment and try again.")
    if "audio_too_short" in response.text or "invalid_media_file" in response.text:
        raise GroqError(
            422, "I didn't get any sound. Tap the button, speak, then tap again when you finish."
        )
    raise GroqError(502, "The AI service could not handle that request. Please try again.")


def transcribe(filename: str, audio: bytes, content_type: str) -> tuple[str, str | None]:
    """Return the spoken text and its language. The text is empty if nobody spoke."""
    result = post(
        "/audio/transcriptions",
        files={"file": (filename, audio, content_type)},
        data={"model": WHISPER_MODEL, "response_format": "verbose_json"},
    )
    # Whisper can invent words for silent audio, so drop segments it marks as silence.
    segments = result.get("segments")
    if segments and all(segment.get("no_speech_prob", 0) > 0.6 for segment in segments):
        return "", None
    return result["text"].strip(), result.get("language")


def generate_reply(messages: list[dict]) -> str:
    result = post(
        "/chat/completions",
        json={
            "model": LLM_MODEL,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}, *messages],
            "reasoning_effort": "low",
            "include_reasoning": False,
            "max_completion_tokens": 1024,
        },
    )
    reply = (result["choices"][0]["message"].get("content") or "").strip()
    if not reply:
        raise GroqError(502, "The assistant had no reply. Please try again.")
    return reply
