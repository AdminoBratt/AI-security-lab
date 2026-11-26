"""Scope guard: decides whether a target is allowed BEFORE any tool runs.

The AI never gets to decide this. Every tool calls the guard, and the guard
only says yes for hosts, ports, paths and test kinds listed in scope.yaml.
"""

from __future__ import annotations

import ipaddress
import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

import yaml


class ScopeError(Exception):
    """Raised when a request is outside the allowed scope."""


DEFAULT_PORTS = {"http": 80, "https": 443}


@dataclass
class Target:
    host: str | None = None
    cidr: ipaddress.IPv4Network | ipaddress.IPv6Network | None = None
    ports: list[int] = field(default_factory=list)

    def matches(self, host: str, port: int) -> bool:
        if self.ports and port not in self.ports:
            return False
        if self.host is not None:
            return host.lower() == self.host.lower()
        if self.cidr is not None:
            try:
                return ipaddress.ip_address(host) in self.cidr
            except ValueError:
                return False  # a name never matches an IP range
        return False


@dataclass
class Scope:
    project: str
    targets: list[Target]
    code_paths: list[Path]
    allowed_tests: set[str]
    needs_approval: set[str]
    max_requests_per_second: float = 5.0
    max_agent_steps: int = 40

    # ---- loading -------------------------------------------------------
    @classmethod
    def load(cls, path: str | os.PathLike = "scope.yaml") -> "Scope":
        with open(path, encoding="utf-8") as fh:
            raw = yaml.safe_load(fh) or {}
        return cls.from_dict(raw)

    @classmethod
    def from_dict(cls, raw: dict) -> "Scope":
        targets = []
        for item in raw.get("targets") or []:
            ports = [int(p) for p in item.get("ports") or []]
            if "host" in item:
                targets.append(Target(host=str(item["host"]), ports=ports))
            elif "cidr" in item:
                targets.append(Target(cidr=ipaddress.ip_network(item["cidr"], strict=False), ports=ports))
            else:
                raise ValueError(f"scope target needs 'host' or 'cidr': {item!r}")
        if not targets:
            raise ValueError("scope.yaml has no targets; refusing to run with an empty scope")
        return cls(
            project=str(raw.get("project", "unnamed")),
            targets=targets,
            code_paths=[Path(p).resolve() for p in raw.get("code_paths") or []],
            allowed_tests=set(raw.get("allowed_tests") or []),
            needs_approval=set(raw.get("needs_approval") or []),
            max_requests_per_second=float(raw.get("max_requests_per_second", 5)),
            max_agent_steps=int(raw.get("max_agent_steps", 40)),
        )

    # ---- checks --------------------------------------------------------
    def check_test(self, kind: str) -> None:
        if kind not in self.allowed_tests:
            raise ScopeError(f"test kind '{kind}' is not in allowed_tests")

    def check_host(self, host: str, port: int) -> None:
        host = (host or "").strip().rstrip(".")
        if not host:
            raise ScopeError("empty host")
        if not any(t.matches(host, port) for t in self.targets):
            raise ScopeError(f"{host}:{port} is not in scope")

    def check_url(self, url: str) -> tuple[str, int]:
        """Validate a URL and return (host, port). Rejects tricks like user@host."""
        parts = urlsplit(url)
        if parts.scheme not in DEFAULT_PORTS:
            raise ScopeError(f"only http/https URLs are allowed, got '{parts.scheme}'")
        if parts.username or parts.password or "@" in parts.netloc:
            raise ScopeError("URLs with user info (user@host) are not allowed")
        host = parts.hostname
        try:
            port = parts.port or DEFAULT_PORTS[parts.scheme]
        except ValueError as exc:
            raise ScopeError(f"invalid port in URL: {exc}") from exc
        self.check_host(host or "", port)
        return host or "", port

    def check_path(self, path: str | os.PathLike) -> Path:
        resolved = Path(path).resolve()
        for allowed in self.code_paths:
            if resolved == allowed or allowed in resolved.parents:
                return resolved
        raise ScopeError(f"path {resolved} is outside code_paths")

    def requires_approval(self, kind: str) -> bool:
        return kind in self.needs_approval

    def describe(self) -> str:
        """Human/LLM readable summary, used in the agent's instructions."""
        lines = [f"Project: {self.project}", "Allowed targets:"]
        for t in self.targets:
            name = t.host or str(t.cidr)
            ports = ", ".join(str(p) for p in t.ports) or "any port"
            lines.append(f"  - {name} (ports: {ports})")
        if self.code_paths:
            lines.append("Code folders: " + ", ".join(str(p) for p in self.code_paths))
        lines.append("Allowed test kinds: " + ", ".join(sorted(self.allowed_tests)))
        return "\n".join(lines)
