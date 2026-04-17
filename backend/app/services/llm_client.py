"""Minimal sync client: Ollama or OpenAI-compatible chat (Groq, LM Studio, vLLM, etc.)."""

from __future__ import annotations

import logging
from typing import Any

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


def _strip_model_output(text: str) -> str:
    t = (text or "").strip()
    if t.startswith('"') and t.endswith('"'):
        t = t[1:-1].strip()
    return t


def chat_completion(messages: list[dict[str, str]]) -> str | None:
    """Returns assistant text or None on failure / disabled."""
    if not settings.llm_enabled:
        return None
    try:
        if settings.llm_provider == "ollama":
            return _ollama_chat(messages)
        return _openai_compatible_chat(messages)
    except Exception as exc:  # noqa: BLE001
        logger.warning("LLM call failed, using static tutor text: %s", exc)
        return None


def _ollama_chat(messages: list[dict[str, str]]) -> str | None:
    url = settings.ollama_base_url.rstrip("/") + "/api/chat"
    payload: dict[str, Any] = {
        "model": settings.ollama_model,
        "messages": messages,
        "stream": False,
        "options": {"temperature": 0.65, "num_predict": settings.llm_max_tokens},
    }
    with httpx.Client(timeout=settings.llm_timeout_seconds) as client:
        r = client.post(url, json=payload)
        r.raise_for_status()
        data = r.json()
    msg = data.get("message") or {}
    content = msg.get("content")
    if isinstance(content, str) and content.strip():
        return _strip_model_output(content)
    return None


def _openai_compatible_chat(messages: list[dict[str, str]]) -> str | None:
    base = settings.openai_compatible_base_url.rstrip("/")
    if not base or not settings.openai_compatible_model:
        logger.warning("OpenAI-compatible LLM selected but base URL or model is empty.")
        return None
    url = base + "/chat/completions"
    headers = {"Content-Type": "application/json"}
    if settings.openai_compatible_api_key:
        headers["Authorization"] = f"Bearer {settings.openai_compatible_api_key}"
    payload = {
        "model": settings.openai_compatible_model,
        "messages": messages,
        "max_tokens": settings.llm_max_tokens,
        "temperature": 0.65,
    }
    with httpx.Client(timeout=settings.llm_timeout_seconds) as client:
        r = client.post(url, json=payload, headers=headers)
        r.raise_for_status()
        data = r.json()
    choices = data.get("choices") or []
    if not choices:
        return None
    msg = choices[0].get("message") or {}
    content = msg.get("content")
    if isinstance(content, str) and content.strip():
        return _strip_model_output(content)
    return None
