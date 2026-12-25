"""Shared LLM client with fallback to rule-based when no API key configured."""
import json
import logging
from typing import Optional

from openai import OpenAI

from app.config import settings

logger = logging.getLogger(__name__)

_client: Optional[OpenAI] = None


def get_client() -> Optional[OpenAI]:
    global _client
    if _client is not None:
        return _client
    if not settings.openai_api_key:
        return None
    kwargs = {"api_key": settings.openai_api_key}
    if settings.openai_base_url:
        kwargs["base_url"] = settings.openai_base_url
    _client = OpenAI(**kwargs)
    return _client


def llm_chat(prompt: str, temperature: float = 0.7) -> Optional[str]:
    """Send a chat completion request. Returns None if LLM unavailable."""
    client = get_client()
    if client is None:
        return None
    try:
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        logger.warning(f"LLM call failed: {e}")
        return None


def llm_json(prompt: str, temperature: float = 0.3) -> Optional[dict | list]:
    """Send LLM request and parse JSON response. Returns None on failure."""
    raw = llm_chat(prompt, temperature=temperature)
    if raw is None:
        return None
    # Strip markdown code blocks if present
    text = raw.strip()
    if text.startswith("```"):
        lines = text.split("\n")
        lines = [l for l in lines if not l.strip().startswith("```")]
        text = "\n".join(lines)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        logger.warning(f"Failed to parse LLM JSON response: {text[:200]}")
        return None
