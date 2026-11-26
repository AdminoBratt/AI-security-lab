"""Talks to a local model through an OpenAI-compatible API.

Ollama, llama.cpp's server and vLLM all speak this format, so you can swap the
model server without touching the agent. Nothing here calls a paid service.
"""

from __future__ import annotations

import os

import requests


class LLMClient:
    def __init__(self, base_url: str | None = None, model: str | None = None, timeout: int = 600):
        # Inside Docker the model server is reachable as "ollama"; on the host it is localhost.
        self.base_url = (base_url or os.environ.get("LLM_BASE_URL", "http://ollama:11434/v1")).rstrip("/")
        self.model = model or os.environ.get("LLM_MODEL", "qwen3:8b")
        self.timeout = timeout

    def chat(self, messages: list[dict], tools: list[dict] | None = None, temperature: float = 0.2) -> dict:
        """Send the conversation and return the assistant message (may contain tool_calls)."""
        payload = {"model": self.model, "messages": messages, "temperature": temperature}
        if tools:
            payload["tools"] = tools
        resp = requests.post(f"{self.base_url}/chat/completions", json=payload, timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]
