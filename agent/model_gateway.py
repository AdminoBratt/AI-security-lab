"""The model gateway: the agent's one door to a hosted model (Claude's API or any OpenAI-compatible one).

The agent's toolbox has no internet. The gateway sits on the sealed lab network and the egress
network, like the Ollama server, and passes the agent's chat requests on to the hosted model:

    toolbox --http--> model-gateway:8890/v1/chat/completions --https--> the endpoint you saved

It forwards ONLY chat requests, ONLY to the endpoints listed in hosted_models.json (written by the
Character window, gitignored), and adds the API key itself, so the key never travels through the agent.

    python -m agent.model_gateway [port]

hosted_models.json: [{"name": "claude-sonnet-5-5", "url": "https://api.anthropic.com/v1", "key": "..."}]
"""

from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOSTED = Path("hosted_models.json")  # relative to the repo, which every container mounts at its workdir
PORT = 8890
URL = re.compile(r"(https://[\w.-]+(:\d+)?|http://(127\.0\.0\.1|localhost)(:\d+)?)(/[\w.~/-]*)?")  # a key only crosses https


def hosted() -> dict[str, dict]:
    """The saved hosted models by name. A broken or missing file means none, never a crash."""
    try:
        rows = json.loads(HOSTED.read_text(encoding="utf-8"))
        return {r["name"]: r for r in rows if isinstance(r, dict) and isinstance(r.get("name"), str)}
    except (OSError, ValueError, TypeError):
        return {}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # only the request line: never headers or bodies
        sys.stderr.write("model-gateway: " + fmt % args + "\n")

    def _say(self, code: int, body: bytes, kind: str = "application/json") -> None:
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _error(self, code: int, message: str) -> None:
        self._say(code, json.dumps({"error": {"message": message}}).encode())

    def do_POST(self):
        if self.path.rstrip("/") not in ("/v1/chat/completions", "/chat/completions"):
            return self._error(404, "the gateway only forwards chat requests")
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            name = body["model"]
        except (ValueError, KeyError, TypeError):
            return self._error(400, "send a JSON chat request with a model name")
        entry = hosted().get(name)
        if not entry:
            return self._error(404, f"{name!r} is not a hosted model. Add it in the Character window.")
        url, key = str(entry.get("url") or ""), str(entry.get("key") or "").strip()
        if not URL.fullmatch(url):
            return self._error(400, f"{name}: the endpoint must be an https:// address, got {url!r}")
        if not key:
            return self._error(401, f"No API key saved for {name}. Add your key in the Character window.")
        req = urllib.request.Request(url.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
        try:
            with urllib.request.urlopen(req, timeout=900) as resp:
                return self._say(resp.status, resp.read())
        except urllib.error.HTTPError as exc:  # the provider's own answer (bad key, no credit, ...) goes back as is
            return self._say(exc.code, exc.read())
        except (urllib.error.URLError, OSError) as exc:
            return self._error(502, f"cannot reach {url}: {getattr(exc, 'reason', exc)}")


def main(argv: list[str] | None = None) -> int:
    port = int((argv or sys.argv[1:] or [PORT])[0])
    print(f"Model gateway on :{port}, forwarding to the endpoints in {HOSTED}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
