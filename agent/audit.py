"""Audit log: every tool call, refusal and model message is written to disk.

Each run gets its own folder under runs/, so you can review exactly what the
agent did. The transcripts are also raw material for training data later.
"""

from __future__ import annotations

import json
import time
import uuid
from pathlib import Path
from typing import Any


class AuditLog:
    def __init__(self, root: str | Path = "runs", run_id: str | None = None):
        self.run_id = run_id or time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:6]
        self.dir = Path(root) / self.run_id
        self.dir.mkdir(parents=True, exist_ok=True)
        self.log_path = self.dir / "audit.jsonl"

    def event(self, kind: str, **data: Any) -> None:
        record = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "kind": kind, **data}
        with self.log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, default=str) + "\n")

    def save_json(self, name: str, obj: Any) -> Path:
        path = self.dir / name
        path.write_text(json.dumps(obj, indent=2, default=str), encoding="utf-8")
        return path
