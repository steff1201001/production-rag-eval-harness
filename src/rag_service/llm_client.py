"""Optional OpenAI-compatible chat client used when an API key is configured."""

from __future__ import annotations

from typing import Any

import httpx

from rag_service.config import Settings


class LLMClientError(RuntimeError):
    """Raised when the remote model call fails."""


class OpenAIChatClient:
    def __init__(self, settings: Settings) -> None:
        if not settings.openai_api_key:
            raise ValueError("OpenAI client requires an API key")
        self.settings = settings

    def complete(self, system_prompt: str, user_prompt: str, *, temperature: float = 0.0) -> str:
        url = self.settings.openai_base_url.rstrip("/") + "/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.settings.openai_api_key}",
            "Content-Type": "application/json",
        }
        payload: dict[str, Any] = {
            "model": self.settings.openai_model,
            "temperature": temperature,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        try:
            with httpx.Client(timeout=self.settings.openai_timeout_seconds) as client:
                response = client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPError as exc:
            raise LLMClientError(f"LLM request failed: {exc}") from exc

        try:
            return str(data["choices"][0]["message"]["content"]).strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMClientError("LLM response was missing message content") from exc
