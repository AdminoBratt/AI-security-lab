"""Talks to the model server. Which model and server come from model.yaml (or the Character window).

Two backends:
  ollama  -> Ollama's own chat API, which lets us set the context size per request.
  openai  -> the OpenAI-compatible API that llama.cpp's server and vLLM speak, and that the
             model gateway (agent/model_gateway.py) speaks for hosted models such as Claude's API.

Either way the agent gets the same reply shape back, so you can swap the model
or the server without touching the agent. No API key ever passes through here: the gateway adds it.
"""

from __future__ import annotations

import requests

from .model_config import ModelConfig, load


class LLMClient:
    def __init__(self, config: ModelConfig | None = None):
        self.config = config or load()
        self.model = self.config.name
        self._send_temperature = True  # some hosted models (e.g. Claude Sonnet 5.5) reject it; we learn that once
        base = self.config.base_url.rstrip("/")
        # Accept ".../v1" for either backend, as older settings used it.
        if self.config.backend == "ollama" and base.endswith("/v1"):
            base = base[: -len("/v1")]
        if self.config.backend == "openai" and not base.endswith("/v1"):
            base = base + "/v1"
        self.base_url = base

    def chat(self, messages: list[dict], tools: list[dict] | None = None, temperature: float | None = None) -> dict:
        """Send the conversation and return the assistant message (may contain tool_calls)."""
        temperature = self.config.temperature if temperature is None else temperature
        if self.config.backend == "ollama":
            return self._chat_ollama(messages, tools, temperature)
        return self._chat_openai(messages, tools, temperature)

    def _chat_openai(self, messages, tools, temperature) -> dict:
        payload = {"model": self.model, "messages": messages}
        if self._send_temperature:
            payload["temperature"] = temperature
        if tools:
            payload["tools"] = tools
        resp = requests.post(f"{self.base_url}/chat/completions", json=payload, timeout=self.config.timeout)
        if self._send_temperature and resp.status_code == 400 and "temperature" in resp.text:
            self._send_temperature = False  # this model rejects temperature; drop it for the rest of the run
            del payload["temperature"]
            resp = requests.post(f"{self.base_url}/chat/completions", json=payload, timeout=self.config.timeout)
        if not resp.ok:  # say why (e.g. "No API key saved"), not only the status code
            raise RuntimeError(f"Model server said {resp.status_code}: {resp.text[:500]}")
        return resp.json()["choices"][0]["message"]

    def _chat_ollama(self, messages, tools, temperature) -> dict:
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": temperature, "num_ctx": self.config.context_size},
        }
        if tools:
            payload["tools"] = tools
        resp = requests.post(f"{self.base_url}/api/chat", json=payload, timeout=self.config.timeout)
        if resp.status_code == 404 and "not found" in resp.text.lower():
            raise RuntimeError(f"Ollama has no model called {self.model!r}. Pull it first:\n"
                               f"    docker compose exec ollama ollama pull {self.model}")
        resp.raise_for_status()
        msg = resp.json().get("message", {})
        # Give tool calls an id and the OpenAI shape the agent expects.
        calls = [
            {"id": c.get("id") or f"call_{i}", "type": "function",
             "function": {"name": c.get("function", {}).get("name", ""),
                          "arguments": c.get("function", {}).get("arguments", {})}}
            for i, c in enumerate(msg.get("tool_calls") or [], 1)
        ]
        out = {"role": "assistant", "content": msg.get("content") or ""}
        if calls:
            out["tool_calls"] = calls
        return out
