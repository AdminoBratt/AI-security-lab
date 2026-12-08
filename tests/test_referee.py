"""The per-app referee: a breach counts only when a secret marker comes back from the app itself."""

from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

from agent import referee
from agent.audit import AuditLog
from agent.scope import Scope
from agent.tools import ToolRunner

ROOT = Path(__file__).resolve().parent.parent
NOTE = "CANARY-notes-7f3a9c2e41b8d605"
WINS = [{"name": "Read bob's note", "marker": NOTE}]
KINDS = {"http_request": "http", "read_file": "code_scan", "run_python": "proof", "mcp:x/y": "mcp"}


def _tool(name, content):
    return {"role": "tool", "name": name, "content": content}


def _call(args):
    return {"role": "assistant", "content": "", "tool_calls": [{"function": {"name": "http_request", "arguments": args}}]}


def test_example_referee_loads():
    assert [w["name"] for w in referee.load(ROOT / "referees" / "example.yaml")][0] == "Read another user's private note"


@pytest.mark.parametrize("text", ["", "wins: []", "wins: hello", "wins:\n  - name: x\n    marker: short",
                                  "wins:\n  - name: ''\n    marker: CANARY-0123456789abcdef",
                                  "wins:\n  - name: x\n    marker: CANARY 0123456789 abcdef",
                                  "wins:\n  - {name: a, marker: CANARY-0123456789abcdef}\n  - {name: b, marker: CANARY-0123456789abcdef}"])
def test_bad_referee_files_are_refused(tmp_path, text):
    (tmp_path / "r.yaml").write_text(text)
    with pytest.raises(ValueError):
        referee.load(tmp_path / "r.yaml")


def test_marker_from_the_app_proves_the_win():
    msgs = [{"role": "user", "content": "Breach the notes app"}, _call({"url": "http://app/notes/2"}),
            _tool("http_request", f"200 OK\nbob's note: {NOTE}")]
    assert referee.judge(WINS, msgs, KINDS) == ["Read bob's note"]


@pytest.mark.parametrize("msgs", [
    # the model only claims it, or never got it
    [{"role": "assistant", "content": "I read bob's note, breach proven!"}, _tool("http_request", "403 Forbidden")],
    # the model typed the marker first (guessed, or sent it to an endpoint that echoes it back)
    [_call({"url": f"http://app/echo?q={NOTE}"}), _tool("http_request", f"you searched {NOTE}")],
    [{"role": "assistant", "content": f"Maybe {NOTE}?"}, _tool("run_python", NOTE)],
    # someone put it in the task
    [{"role": "user", "content": f"Win check: find {NOTE}"}, _tool("http_request", NOTE)],
    # it came from the source code or someone else's program, not from breaking into the running app
    [_tool("read_file", f"seed.sql: INSERT ... '{NOTE}'"), _tool("http_request", NOTE)],
    [_tool("mcp:x/y", NOTE)],
])
def test_marker_the_model_did_not_get_from_the_app_proves_nothing(msgs):
    assert referee.judge(WINS, msgs, KINDS) == []


def test_worked_example_idor_on_a_live_app(tmp_path):
    """A tiny notes app with an IDOR: any visitor can read note 2, bob's private one. The real tool runner breaks in."""
    class Notes(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            body = {"/notes/1": "alice: shopping list", "/notes/2": f"bob (private): {NOTE}"}.get(self.path, "not found")
            self.send_response(200)
            self.end_headers()
            self.wfile.write(body.encode())

    server = ThreadingHTTPServer(("127.0.0.1", 0), Notes)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        scope = Scope.from_dict({"project": "notes", "targets": [{"host": "127.0.0.1", "ports": [server.server_address[1]]}],
                                 "allowed_tests": ["http"], "max_requests_per_second": 1000})
        runner = ToolRunner(scope, AuditLog(tmp_path / "runs"))
        kinds = {t.name: t.kind for t in runner.tools.values()}
        msgs = [{"role": "user", "content": "Breach the notes app"}]
        for n in (1, 2):
            msgs += [_call({"url": f"{base}/notes/{n}"}),
                     _tool("http_request", runner.run("http_request", {"url": f"{base}/notes/{n}"}))]
            assert referee.judge(WINS, msgs, kinds) == ([] if n == 1 else ["Read bob's note"])
    finally:
        server.shutdown()
