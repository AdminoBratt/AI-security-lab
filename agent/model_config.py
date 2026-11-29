"""Reads model.yaml: the one file that says which model the agent talks to.

Order of precedence (most specific wins):
    command-line flag  >  environment variable  >  model.yaml  >  built-in default

So swapping a model is a one-line edit in model.yaml, and a quick experiment is
`python -m agent --model qwen3:4b` without touching the file.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, fields, replace
from pathlib import Path

import yaml

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "model.yaml"
BACKENDS = ("ollama", "openai")

# Environment variable -> field. Empty values count as "not set".
ENV_VARS = {
    "LLM_MODEL": "name",
    "LLM_BACKEND": "backend",
    "LLM_BASE_URL": "base_url",
    "LLM_CONTEXT_SIZE": "context_size",
}


@dataclass(frozen=True)
class ModelConfig:
    name: str = "qwen3:1.7b"
    backend: str = "ollama"
    base_url: str = "http://ollama:11434"
    context_size: int = 4096
    temperature: float = 0.2
    timeout: int = 900

    def __post_init__(self):
        if not str(self.name).strip():
            raise ValueError("model.yaml: `name` is empty; set it to a model you pulled, e.g. qwen3:1.7b")
        if self.backend not in BACKENDS:
            raise ValueError(f"model.yaml: backend must be one of {BACKENDS}, got {self.backend!r}")
        if int(self.context_size) < 512:
            raise ValueError("model.yaml: context_size must be at least 512")


def _coerce(name: str, value):
    kind = {f.name: f.type for f in fields(ModelConfig)}[name]
    if kind in ("int", int):
        return int(value)
    if kind in ("float", float):
        return float(value)
    return str(value)


def load(path: str | Path | None = None, env: dict | None = None, **overrides) -> ModelConfig:
    """Build the active config: defaults, then model.yaml, then env vars, then overrides (e.g. CLI flags)."""
    env = os.environ if env is None else env
    path = Path(path) if path else DEFAULT_PATH
    values: dict = {}
    if path.exists():
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if not isinstance(raw, dict):
            raise ValueError(f"{path}: expected `key: value` lines")
        known = {f.name for f in fields(ModelConfig)}
        unknown = set(raw) - known
        if unknown:
            raise ValueError(f"{path}: unknown setting(s) {sorted(unknown)}; allowed: {sorted(known)}")
        values.update(raw)
    for var, field_name in ENV_VARS.items():
        if env.get(var):
            values[field_name] = env[var]
    values.update({k: v for k, v in overrides.items() if v is not None})
    values = {k: _coerce(k, v) for k, v in values.items()}
    return replace(ModelConfig(), **values)
