"""The agent's "hands": security tools wrapped so each one checks the scope first.

Each tool has:
  - a name and description (shown to the model),
  - a JSON schema for its arguments,
  - a test kind (matched against allowed_tests / needs_approval in scope.yaml),
  - a function that does the work and returns text for the model to read.

The ToolRunner is the only way the agent can run a tool. It enforces scope,
asks for approval when needed, rate-limits, and writes everything to the audit log.
"""

from __future__ import annotations

import ast
import json
import os
import re
import shutil
import subprocess
import time
import uuid
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urljoin

import requests

from .audit import AuditLog
from .scope import Scope, ScopeError

MAX_OUTPUT_CHARS = 6000
SUBPROCESS_TIMEOUT = 600
NUCLEI_TIMEOUT = 180  # a full nuclei sweep takes far longer; return what it found so far instead


def _truncate(text: str, limit: int = MAX_OUTPUT_CHARS) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n... [truncated {len(text) - limit} characters]"


def _run(cmd: list[str], timeout: int = SUBPROCESS_TIMEOUT) -> str:
    if shutil.which(cmd[0]) is None:
        return f"ERROR: '{cmd[0]}' is not installed in this container."
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        partial = exc.stdout or ""
        partial = partial.decode(errors="replace") if isinstance(partial, bytes) else partial
        return _truncate(f"STOPPED: {cmd[0]} hit the {timeout}s limit. Results so far:\n"
                         f"{partial.strip() or '(none)'}")
    out = proc.stdout + (("\nSTDERR:\n" + proc.stderr) if proc.stderr.strip() else "")
    return _truncate(out.strip() or f"(no output, exit code {proc.returncode})")


@dataclass
class Tool:
    name: str
    kind: str
    description: str
    parameters: dict
    func: Callable[["ToolRunner", dict], str]

    def schema(self) -> dict:
        """OpenAI-compatible tool definition (Ollama, llama.cpp and vLLM accept this)."""
        return {
            "type": "function",
            "function": {"name": self.name, "description": self.description, "parameters": self.parameters},
        }


# ---------------------------------------------------------------------------
# Tool implementations. Each one validates its targets with runner.scope.
# ---------------------------------------------------------------------------

def http_request(runner: "ToolRunner", args: dict) -> str:
    url = args["url"]
    runner.scope.check_url(url)
    method = args.get("method", "GET").upper()
    if method not in {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}:
        raise ScopeError(f"HTTP method {method} not allowed")
    headers = args.get("headers") or {}
    if args.get("keep_headers"):  # e.g. an Authorization token from a login, reused on every later call
        runner.session.headers.update(headers)
    body = args.get("body")
    resp = runner.session.request(  # the shared session keeps cookies, so a login sticks
        method,
        url,
        headers=headers,
        data=body if isinstance(body, str) else None,
        json=body if isinstance(body, (dict, list)) else None,
        timeout=20,
        allow_redirects=False,  # a redirect could point outside scope; the model must request it explicitly
    )
    head = "\n".join(f"{k}: {v}" for k, v in resp.headers.items())
    return _truncate(f"HTTP {resp.status_code}\n{head}\n\n{resp.text}")


class _PageParser(HTMLParser):
    """Pulls the title, links and forms out of a page so a small model does not have to read raw HTML."""

    def __init__(self):
        super().__init__()
        self.title, self.links, self.forms, self.text = "", [], [], []
        self._in = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("a", "link", "script", "iframe") and (a.get("href") or a.get("src")):
            self.links.append(a.get("href") or a.get("src"))
        elif tag == "form":
            self.forms.append({"action": a.get("action", ""), "method": (a.get("method") or "GET").upper(),
                               "inputs": []})
        elif tag in ("input", "textarea", "select") and self.forms and a.get("name"):
            self.forms[-1]["inputs"].append(f"{a['name']}={a.get('value', '')}")
        self._in = tag

    def handle_endtag(self, tag):
        self._in = ""

    def handle_data(self, data):
        if self._in == "title":
            self.title += data.strip()
        elif self._in not in ("script", "style") and data.strip():
            self.text.append(data.strip())


def browse(runner: "ToolRunner", args: dict) -> str:
    """GET a page like a browser: keeps cookies, follows redirects only while they stay in scope."""
    url = args["url"]
    for _ in range(6):
        runner.scope.check_url(url)
        resp = runner.session.get(url, timeout=20, allow_redirects=False)
        if resp.status_code not in (301, 302, 303, 307, 308) or "location" not in resp.headers:
            break
        url = urljoin(url, resp.headers["location"])  # checked against scope at the top of the next pass
    else:
        return f"STOPPED: too many redirects, last one pointed to {url}"
    head = f"HTTP {resp.status_code} {url}\nCookies held: {', '.join(runner.session.cookies.keys()) or 'none'}"
    if "html" not in resp.headers.get("content-type", ""):
        return _truncate(f"{head}\n\n{resp.text}")
    page = _PageParser()
    page.feed(resp.text)
    links = sorted({urljoin(url, link) for link in page.links})
    forms = [{**f, "action": urljoin(url, f["action"])} for f in page.forms]
    return _truncate(f"{head}\nTitle: {page.title}\n\nLinks:\n" + "\n".join(links) +
                     f"\n\nForms:\n{json.dumps(forms, indent=1)}\n\nText:\n" + " ".join(page.text))


# Common hidden paths. Generic on purpose: a list of answers for one app would teach nothing.
COMMON_PATHS = ["admin", "administrator", "api", "api-docs", "swagger.json", "swagger-ui", "graphql", "rest",
                "login", "register", "user", "users", "account", "profile", "dashboard", "config", "settings",
                "debug", "console", "status", "health", "metrics", "server-status", "backup", "backups",
                "old", "test", "tmp", "uploads", "files", "ftp", "download", "logs", "log", "private", "secret",
                ".git/HEAD", ".env", ".htaccess", "robots.txt", "sitemap.xml", "security.txt",
                ".well-known/security.txt", "phpinfo.php", "web.config", "package.json"]


def find_paths(runner: "ToolRunner", args: dict) -> str:
    """Try common paths on an in-scope site and list the ones that really exist."""
    base = args["url"].rstrip("/") + "/"
    runner.scope.check_url(base)
    words = [str(w).lstrip("/") for w in args.get("words") or COMMON_PATHS][:200]
    gap = 1.0 / max(runner.scope.max_requests_per_second, 0.1)

    def probe(path: str) -> tuple[int, int]:
        time.sleep(gap)
        r = runner.session.get(base + path, timeout=10, allow_redirects=False)
        return r.status_code, len(r.content)

    # Single-page apps answer every unknown path with the same page; learn that answer and skip it.
    fallback = probe(f"no-such-page-{uuid.uuid4().hex[:8]}")
    hits = []
    for w in words:
        runner.scope.check_url(base + w)
        status, size = probe(w)
        if status != 404 and (status, size) != fallback:
            hits.append(f"{status}  {size:>7} bytes  {base}{w}")
    return "\n".join(hits) or f"No paths found among {len(words)} tried."


def check_scoreboard(runner: "ToolRunner", args: dict) -> str:
    """Ask Juice Shop which breach challenges are solved: the agent's way to see if its exploit really worked."""
    from .agent import juice_shop_solved  # agent.py imports this module, so import late
    solved = juice_shop_solved(runner.scope, args.get("base_url") or "http://juice-shop:3000")
    if solved is None:
        return "Could not read the scoreboard (Juice Shop not in scope or not running). Nothing is proven."
    return ("Proven breaches solved so far:\n" + "\n".join(sorted(solved))) if solved else \
        "No breach challenge is solved yet. Nothing is proven."


PROOF_TIMEOUT = 60
PROOF_QUEUE = Path(os.environ.get("PROOF_QUEUE", "/workspace/proof-queue"))  # shared with the prover container


def run_python(runner: "ToolRunner", args: dict) -> str:
    """Run a short Python proof script in the prover container, whose only way out is the scope proxy
    (agent/prover.py, agent/proof_proxy.py). With no prover running, nothing runs."""
    code = str(args["code"])
    proofs = runner.audit.dir / "proofs"
    proofs.mkdir(parents=True, exist_ok=True)
    script = proofs / f"proof-{len(list(proofs.glob('proof-*.py'))) + 1}.py"  # kept as evidence
    script.write_text(code, encoding="utf-8")
    if not PROOF_QUEUE.is_dir():
        return "ERROR: the prover is not running, so proof scripts can't run. Start the sandbox: docker compose up -d"
    job = PROOF_QUEUE / f"{runner.audit.run_id}-{script.stem}.py"
    job.with_suffix(".tmp").write_text(code, encoding="utf-8")
    job.with_suffix(".tmp").rename(job)  # the prover only picks up whole scripts
    out = job.with_suffix(".out")
    deadline = time.monotonic() + PROOF_TIMEOUT + 15
    while not out.exists():
        if time.monotonic() > deadline:
            return "ERROR: no answer from the prover. Is its container running? (docker compose ps)"
        time.sleep(0.2)
    text = out.read_text(encoding="utf-8")
    out.unlink()
    return _truncate(text)


def _split_host_port(host: str) -> tuple[str, int | None]:
    """Models often write "juice-shop:3000" as the host. Split it; leave IPv6 and odd values alone."""
    name, sep, port = host.rpartition(":")
    if sep and port.isdigit() and ":" not in name:
        return name, int(port)
    return host, None


def port_scan(runner: "ToolRunner", args: dict) -> str:
    host, port = _split_host_port(str(args["host"]).strip())
    ports = [int(p) for p in args.get("ports") or []] or ([port] if port else [])
    if not ports:
        ports = sorted({p for t in runner.scope.targets if t.host == host for p in t.ports})
    if not ports:
        raise ScopeError("give explicit ports; scanning every port is not allowed")
    for p in ports:
        runner.scope.check_host(host, p)
    return _run(["nmap", "-Pn", "-sV", "--max-rate", str(int(runner.scope.max_requests_per_second * 10)),
                 "-p", ",".join(map(str, ports)), host])


def nuclei_scan(runner: "ToolRunner", args: dict) -> str:
    url = args["url"]
    runner.scope.check_url(url)
    severity = args.get("severity", "low,medium,high,critical")
    return _run(["nuclei", "-u", url, "-silent", "-jsonl", "-no-color", "-severity", severity,
                 "-rate-limit", str(int(runner.scope.max_requests_per_second)),
                 "-disable-update-check"], timeout=NUCLEI_TIMEOUT)


def sqli_test(runner: "ToolRunner", args: dict) -> str:
    url = args["url"]
    runner.scope.check_url(url)
    cmd = ["sqlmap", "-u", url, "--batch", "--level", "1", "--risk", "1",  # risk 1 = no destructive payloads
           "--delay", str(1 / max(runner.scope.max_requests_per_second, 0.1)),
           "--output-dir", str(runner.audit.dir / "sqlmap")]
    if args.get("param"):
        cmd += ["-p", args["param"]]
    if args.get("data"):
        cmd += ["--data", args["data"]]
    return _run(cmd)


def code_scan(runner: "ToolRunner", args: dict) -> str:
    path = runner.scope.check_path(args["path"])
    config = args.get("config", "/opt/semgrep-rules")
    out = _run(["semgrep", "scan", "--config", config, "--json", "--quiet", "--metrics", "off", str(path)],
               timeout=1200)
    try:  # shrink the JSON to what the model needs
        data = json.loads(out)
        hits = [
            {
                "rule": r["check_id"],
                "file": r["path"],
                "line": r["start"]["line"],
                "severity": r["extra"].get("severity"),
                "message": r["extra"].get("message", "")[:300],
                "code": r["extra"].get("lines", "")[:300],
            }
            for r in data.get("results", [])
        ]
        return _truncate(json.dumps(hits, indent=1))
    except (json.JSONDecodeError, KeyError, TypeError):
        return out


def read_file(runner: "ToolRunner", args: dict) -> str:
    path = runner.scope.check_path(args["path"])
    if path.is_dir():
        return "\n".join(sorted(p.name + ("/" if p.is_dir() else "") for p in path.iterdir()))
    return _truncate(path.read_text(encoding="utf-8", errors="replace"))


def report_finding(runner: "ToolRunner", args: dict) -> str:
    finding = {
        "title": args["title"],
        "severity": args.get("severity", "medium"),
        "target": args.get("target", ""),
        "evidence": args.get("evidence", ""),
        "fix": args.get("fix", ""),
        "verified": bool(args.get("verified", False)),
    }
    runner.findings.append(finding)
    return f"Recorded finding #{len(runner.findings)}: {finding['title']}"


TOOLS: list[Tool] = [
    Tool("http_request", "http", "Send one HTTP request to an in-scope URL and return status, headers and body.",
         {"type": "object", "properties": {
             "url": {"type": "string"},
             "method": {"type": "string", "description": "GET, POST, PUT, ..."},
             "headers": {"type": "object"},
             "body": {"description": "string or JSON object"},
             "keep_headers": {"type": "boolean",
                              "description": "true = send these headers on every later request too (e.g. a token)"}},
          "required": ["url"]}, http_request),
    Tool("browse", "http", "Open an in-scope page like a browser: keeps cookies, follows in-scope redirects, "
         "and lists the page's links, forms and text.",
         {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]}, browse),
    Tool("find_paths", "web_scan", "Look for hidden pages and files (admin, backup, ftp, .git, ...) on an "
         "in-scope site. Lists only paths that really exist.",
         {"type": "object", "properties": {
             "url": {"type": "string", "description": "site root, e.g. http://juice-shop:3000"},
             "words": {"type": "array", "items": {"type": "string"}, "description": "optional own list of paths"}},
          "required": ["url"]}, find_paths),
    Tool("check_scoreboard", "http", "Check which breach challenges the Juice Shop scoreboard counts as solved. "
         "Use it after an exploit: only a solved challenge proves a breach.",
         {"type": "object", "properties": {"base_url": {"type": "string"}}}, check_scoreboard),
    Tool("port_scan", "recon", "Scan given ports on an in-scope host with nmap service detection.",
         {"type": "object", "properties": {
             "host": {"type": "string"},
             "ports": {"type": "array", "items": {"type": "integer"}}},
          "required": ["host"]}, port_scan),
    Tool("nuclei_scan", "web_scan", "Run nuclei vulnerability templates against an in-scope URL.",
         {"type": "object", "properties": {
             "url": {"type": "string"},
             "severity": {"type": "string", "description": "comma list, e.g. medium,high,critical"}},
          "required": ["url"]}, nuclei_scan),
    Tool("sqli_test", "sqli", "Test an in-scope URL parameter for SQL injection with sqlmap (non-destructive settings).",
         {"type": "object", "properties": {
             "url": {"type": "string"},
             "param": {"type": "string"},
             "data": {"type": "string", "description": "POST body, e.g. email=a&password=b"}},
          "required": ["url"]}, sqli_test),
    Tool("run_python", "proof", "Run a short Python 3 script to prove an exploit (e.g. log in with stolen data, "
         "chain several requests). The requests library is available. Only HTTP(S) to in-scope targets works, "
         "through a proxy that is already set for requests and urllib; raw sockets reach nothing. Print the evidence.",
         {"type": "object", "properties": {"code": {"type": "string", "description": "the full Python script"}},
          "required": ["code"]}, run_python),
    Tool("code_scan", "code_scan", "Run semgrep static analysis on an in-scope source folder.",
         {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}, code_scan),
    Tool("read_file", "code_scan", "Read a file or list a folder inside the allowed code paths.",
         {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}, read_file),
    Tool("report_finding", "report", "Record a security finding. Only report what you have evidence for.",
         {"type": "object", "properties": {
             "title": {"type": "string"},
             "severity": {"type": "string", "enum": ["info", "low", "medium", "high", "critical"]},
             "target": {"type": "string"},
             "evidence": {"type": "string", "description": "exact request/response or code that proves it"},
             "fix": {"type": "string"},
             "verified": {"type": "boolean"}},
          "required": ["title", "severity", "evidence"]}, report_finding),
]


# ---------------------------------------------------------------------------
# Forged tools: your own tool as one small Python file in loadouts/forged/<name>.py.
# The file's docstring is the description the model reads, ending in a line "inputs: a, b".
# The script runs in the prover exactly like run_python, with the model's inputs in ARGS,
# so the same network lock holds: it reaches only in-scope targets, through the scope proxy.
# ---------------------------------------------------------------------------

FORGED = Path(__file__).resolve().parent.parent / "loadouts" / "forged"
FORGED_NAME = re.compile(r"[a-z][a-z0-9_]{0,39}")


def forged_tool(name: str, folder: Path = FORGED) -> Tool | None:
    """The forged tool with this name, or None. The file is only parsed here, never run in the toolbox."""
    path = folder / f"{name}.py"
    if not FORGED_NAME.fullmatch(name) or name in {t.name for t in TOOLS} or not path.is_file():
        return None
    code = path.read_text(encoding="utf-8")
    doc = ast.get_docstring(ast.parse(code)) or ""
    found = re.search(r"^inputs:(.*)$", doc, re.M)
    inputs = [i.strip() for i in found.group(1).split(",") if i.strip()] if found else []
    what = re.sub(r"^inputs:.*$", "", doc, flags=re.M).strip()
    if not what or not all(i.isidentifier() for i in inputs):
        raise ValueError(f"{path}: needs a docstring that says what it does, and inputs as plain names")

    def func(runner: "ToolRunner", args: dict) -> str:
        values = {i: str(args[i]) for i in inputs}  # a missing input is a KeyError: bad arguments
        return run_python(runner, {"code": f"ARGS = {values!r}\n{code}"})

    return Tool(name, "proof", what, {"type": "object", "properties": {i: {"type": "string"} for i in inputs},
                                      "required": inputs}, func)


def load_loadout(path: str) -> list[Tool]:
    """Read a loadout file (a list of tool names) and return those tools. Unknown names stop the run."""
    import yaml
    with open(path, encoding="utf-8") as fh:
        raw = yaml.safe_load(fh) or {}
    names = raw.get("tools") or []
    by_name = {t.name: t for t in TOOLS}
    plugged: dict[str, list[str]] = {}  # MCP server -> tools wanted from it
    for n in names:
        if n.startswith("mcp:"):
            server, _, tool = n[4:].partition("/")
            plugged.setdefault(server, []).append(tool)
    for server, wanted in plugged.items():
        spec = (raw.get("mcp_servers") or {}).get(server)
        if not spec or not spec.get("command"):
            raise ValueError(f"{path}: no command given for MCP server '{server}' under mcp_servers")
        from .mcp import mcp_tools
        borrowed = mcp_tools(server, [str(c) for c in spec["command"]], wanted)
        by_name.update({f"mcp:{server}/{w}": t for w, t in zip(wanted, borrowed)})
    by_name.update({n: t for n in names if n not in by_name and (t := forged_tool(n))})
    unknown = [n for n in names if n not in by_name]
    if unknown:
        raise ValueError(f"unknown tools in {path}: {', '.join(unknown)}. Known: {', '.join(by_name)}")
    if not names:
        raise ValueError(f"{path} lists no tools")
    return [by_name[n] for n in names]


class ToolRunner:
    """The single gate between the model and the real world."""

    def __init__(self, scope: Scope, audit: AuditLog, approve: Callable[[str, dict], bool] | None = None,
                 tools: list[Tool] | None = None):
        self.scope = scope
        self.audit = audit
        self.approve = approve or (lambda name, args: False)  # default: deny anything needing approval
        self.tools = {t.name: t for t in (tools or TOOLS)}
        self.findings: list[dict] = []
        self.session = requests.Session()  # one "browser" per run, shared by http_request and browse
        self._last_call = 0.0

    def schemas(self) -> list[dict]:
        return [t.schema() for t in self.tools.values() if t.kind in self.scope.allowed_tests]

    def _rate_limit(self) -> None:
        gap = 1.0 / max(self.scope.max_requests_per_second, 0.1)
        wait = self._last_call + gap - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        self._last_call = time.monotonic()

    def run(self, name: str, args: dict[str, Any]) -> str:
        tool = self.tools.get(name)
        if tool is None:
            self.audit.event("tool_unknown", tool=name, args=args)
            return f"ERROR: unknown tool '{name}'"
        try:
            self.scope.check_test(tool.kind)
            if self.scope.requires_approval(tool.kind):
                if not self.approve(name, args):
                    self.audit.event("tool_denied_by_user", tool=name, args=args)
                    return "DENIED: the operator did not approve this action. Try a different approach."
            self._rate_limit()
            self.audit.event("tool_start", tool=name, args=args)
            result = tool.func(self, args)
            self.audit.event("tool_done", tool=name, result=result[:2000])
            return result
        except ScopeError as exc:
            self.audit.event("tool_refused_scope", tool=name, args=args, reason=str(exc))
            return f"REFUSED (out of scope): {exc}. Only use targets listed in scope."
        except (KeyError, ValueError, TypeError) as exc:
            self.audit.event("tool_bad_args", tool=name, args=args, error=repr(exc))
            return f"ERROR: bad arguments for {name}: {exc!r}"
        except requests.RequestException as exc:
            self.audit.event("tool_error", tool=name, args=args, error=repr(exc))
            return f"ERROR: request failed: {exc}"
        except (RuntimeError, OSError) as exc:  # e.g. an MCP server that crashed or hung
            self.audit.event("tool_error", tool=name, args=args, error=repr(exc))
            return f"ERROR: {name} failed: {exc}"
