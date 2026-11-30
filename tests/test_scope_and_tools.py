"""Tests for the safety layer. These run anywhere: no GPU, no network, no Docker."""

from __future__ import annotations

import json

import pytest

from agent.agent import Agent
from agent.audit import AuditLog
from agent.scope import Scope, ScopeError
from agent.tools import ToolRunner


@pytest.fixture
def scope(tmp_path):
    code = tmp_path / "code"
    code.mkdir()
    (code / "app.py").write_text("print('hi')\n")
    return Scope.from_dict({
        "project": "test",
        "targets": [{"host": "juice-shop", "ports": [3000]}, {"cidr": "10.9.0.0/24", "ports": [80]}],
        "code_paths": [str(code)],
        "allowed_tests": ["http", "code_scan", "report", "sqli"],
        "needs_approval": ["sqli"],
        "max_requests_per_second": 1000,
    })


@pytest.fixture
def runner(scope, tmp_path):
    return ToolRunner(scope, AuditLog(tmp_path / "runs"))


# ---- scope guard ----------------------------------------------------------

@pytest.mark.parametrize("url", [
    "http://juice-shop:3000/",
    "http://JUICE-SHOP:3000/rest/user/login",
    "http://10.9.0.5/",
])
def test_in_scope_urls_pass(scope, url):
    scope.check_url(url)


@pytest.mark.parametrize("url", [
    "http://example.com/",                      # not listed
    "http://juice-shop:8080/",                  # wrong port
    "http://juice-shop/",                       # default port 80 is not allowed
    "http://juice-shop:3000@evil.com/",         # user-info trick
    "http://juice-shop.evil.com:3000/",         # look-alike name
    "ftp://juice-shop:3000/",                   # wrong scheme
    "file:///etc/passwd",
    "http://10.9.1.5/",                         # outside the CIDR
    "http://[::1]:3000/",
])
def test_out_of_scope_urls_refused(scope, url):
    with pytest.raises(ScopeError):
        scope.check_url(url)


def test_path_escape_refused(scope, tmp_path):
    scope.check_path(tmp_path / "code" / "app.py")
    with pytest.raises(ScopeError):
        scope.check_path(tmp_path / "code" / ".." / "secret.txt")
    with pytest.raises(ScopeError):
        scope.check_path("/etc/passwd")


def test_empty_scope_rejected():
    with pytest.raises(ValueError):
        Scope.from_dict({"project": "x", "targets": []})


def test_repo_scope_file_loads():
    s = Scope.load("scope.yaml")
    assert s.targets and "sqli" in s.needs_approval


# ---- tool runner ------------------------------------------------------------

def test_runner_refuses_out_of_scope_without_network(runner):
    out = runner.run("http_request", {"url": "http://example.com/"})
    assert out.startswith("REFUSED")
    events = [json.loads(line)["kind"] for line in runner.audit.log_path.read_text().splitlines()]
    assert "tool_refused_scope" in events


def test_runner_refuses_disallowed_test_kind(runner):
    assert runner.run("port_scan", {"host": "juice-shop"}).startswith("REFUSED")


def test_approval_required_and_denied_by_default(runner):
    out = runner.run("sqli_test", {"url": "http://juice-shop:3000/?q=1"})
    assert out.startswith("DENIED")


def test_read_file_in_scope(runner, tmp_path):
    assert "print('hi')" in runner.run("read_file", {"path": str(tmp_path / "code" / "app.py")})


def test_report_finding(runner):
    runner.run("report_finding", {"title": "XSS", "severity": "high", "evidence": "<script>"})
    assert runner.findings[0]["title"] == "XSS"


def test_only_allowed_tools_shown_to_model(runner):
    names = {s["function"]["name"] for s in runner.schemas()}
    assert "port_scan" not in names and "http_request" in names


# ---- agent loop with a fake model -----------------------------------------------

class FakeLLM:
    """Pretends to be a model that tries to attack an outside site, then stops."""
    model = "fake"

    def __init__(self):
        self.calls = 0

    def chat(self, messages, tools=None, temperature=0.2):
        self.calls += 1
        if self.calls == 1:
            return {"content": "", "tool_calls": [{"id": "1", "type": "function", "function": {
                "name": "http_request", "arguments": json.dumps({"url": "http://bank.example/"})}}]}
        assert messages[-1]["content"].startswith("REFUSED")
        return {"content": "Done."}


def test_agent_loop_cannot_escape_scope(scope, tmp_path):
    audit = AuditLog(tmp_path / "runs")
    agent = Agent(scope, FakeLLM(), ToolRunner(scope, audit), audit)
    assert agent.run("test") == "Done."
    assert (audit.dir / "transcript.json").exists()


# ---- scope.d merge and add_target --------------------------------------------

def test_scope_d_merge(tmp_path):
    (tmp_path / "scope.yaml").write_text(
        "project: p\ntargets:\n  - host: base\n    ports: [80]\nallowed_tests: [http]\n")
    d = tmp_path / "scope.d"
    d.mkdir()
    (d / "extra.yaml").write_text("targets:\n  - host: added\n    ports: [8080]\n")
    s = Scope.load(tmp_path / "scope.yaml")
    hosts = {t.host for t in s.targets}
    assert hosts == {"base", "added"}
    s.check_url("http://added:8080/")


def test_add_target_url_writes_scope(tmp_path):
    import scripts.add_target as at
    (tmp_path / "scope.d").mkdir()
    rc = at.main(["myapp", "--url", "http://10.0.0.5:8080", "--i-own-this", "--root", str(tmp_path)])
    assert rc == 0
    text = (tmp_path / "scope.d" / "myapp.yaml").read_text()
    assert "10.0.0.5" in text and "8080" in text


def test_add_target_rejects_public_ip(tmp_path):
    import scripts.add_target as at
    (tmp_path / "scope.d").mkdir()
    with pytest.raises(SystemExit):
        at.main(["bad", "--url", "http://8.8.8.8/", "--i-own-this", "--root", str(tmp_path)])


# ---- tool fixes from the first Juice Shop run (2026-11-30) ------------------

@pytest.mark.parametrize("raw, expected", [
    ("juice-shop:3000", ("juice-shop", 3000)),
    ("juice-shop", ("juice-shop", None)),
    ("::1", ("::1", None)),                     # IPv6 is not host:port
    ("juice-shop:abc", ("juice-shop:abc", None)),
])
def test_split_host_port(raw, expected):
    from agent.tools import _split_host_port
    assert _split_host_port(raw) == expected


def test_port_scan_host_port_still_scope_checked(scope, tmp_path, monkeypatch):
    from agent import tools
    scope.allowed_tests.add("recon")
    calls = []
    monkeypatch.setattr(tools, "_run", lambda cmd, **kw: calls.append(cmd) or "ok")
    r = ToolRunner(scope, AuditLog(tmp_path / "runs"))
    assert r.run("port_scan", {"host": "juice-shop:3000"}) == "ok"
    assert calls[0][-2:] == ["3000", "juice-shop"]
    assert r.run("port_scan", {"host": "juice-shop:8080"}).startswith("REFUSED")


def test_slow_tool_returns_partial_output_instead_of_hanging():
    import sys
    from agent.tools import _run
    out = _run([sys.executable, "-c", "import time; print('found-1', flush=True); time.sleep(30)"], timeout=2)
    assert out.startswith("STOPPED") and "found-1" in out
