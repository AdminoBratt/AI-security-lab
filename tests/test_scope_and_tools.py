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
    assert json.loads((audit.dir / "tools.json").read_text())[0]["type"] == "function"


class QuitterLLM:
    """A model that gives up at once, every time."""
    model = "fake"

    def chat(self, messages, tools=None, temperature=0.2):
        return {"content": "Nothing found."}


@pytest.mark.parametrize("proven,asks", [(False, 3), (True, 1)])
def test_agent_sent_back_until_proven(scope, tmp_path, proven, asks):
    audit = AuditLog(tmp_path / "runs")
    agent = Agent(scope, QuitterLLM(), ToolRunner(scope, audit), audit, proven=lambda: proven, nudges=2)
    agent.run("test")
    assert sum(m["role"] == "assistant" for m in agent.messages) == asks  # 2 nudges, or none once a breach is proven
    assert any("no breach is proven yet" in m["content"] for m in agent.messages if m["role"] == "user") != proven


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


# ---- M6 tools: browse, find_paths, check_scoreboard (local fake site, no internet) ----------

@pytest.fixture
def site(tmp_path):
    """A tiny local web app: a login form, a cookie, redirects in and out of scope, an SPA fallback."""
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            pages = {
                "/": (200, {"Content-Type": "text/html", "Set-Cookie": "sid=abc"},
                      '<title>Shop</title><a href="/ftp">files</a><form action="/login" method="post">'
                      '<input name="email"><input name="password"></form><script>x()</script>Welcome'),
                "/go": (302, {"Location": "/whoami"}, ""),
                "/away": (302, {"Location": "http://bank.example/"}, ""),
                "/whoami": (200, {"Content-Type": "text/plain"}, self.headers.get("Cookie", "no cookie")),
                "/ftp": (200, {"Content-Type": "text/html"}, "<a href='acquisitions.md'>acquisitions.md</a>"),
            }
            status, headers, body = pages.get(self.path, (200, {"Content-Type": "text/html"}, "<app-root/>"))
            self.send_response(status)
            for k, v in headers.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body.encode())

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]
    scope = Scope.from_dict({"project": "t", "targets": [{"host": "127.0.0.1", "ports": [port]}],
                             "allowed_tests": ["http", "web_scan"], "max_requests_per_second": 1000})
    runner = ToolRunner(scope, AuditLog(tmp_path / "runs"))
    yield runner, f"http://127.0.0.1:{port}"
    server.shutdown()


def test_browse_lists_links_forms_and_keeps_cookies(site):
    runner, base = site
    out = runner.run("browse", {"url": base + "/"})
    assert "Title: Shop" in out and f"{base}/ftp" in out and f"{base}/login" in out
    assert "email=" in out and "x()" not in out and "Welcome" in out and "Cookies held: sid" in out
    # the cookie set by the first page is sent on later calls, through either tool
    assert "sid=abc" in runner.run("browse", {"url": base + "/go"})
    assert "sid=abc" in runner.run("http_request", {"url": base + "/whoami"})


def test_browse_refuses_redirect_out_of_scope(site):
    runner, base = site
    assert runner.run("browse", {"url": base + "/away"}).startswith("REFUSED")


def test_http_request_keep_headers(site):
    runner, base = site
    runner.run("http_request", {"url": base + "/whoami", "headers": {"Authorization": "Bearer t"},
                                "keep_headers": True})
    assert runner.session.headers["Authorization"] == "Bearer t"


def test_find_paths_skips_spa_fallback(site):
    runner, base = site
    out = runner.run("find_paths", {"url": base, "words": ["ftp", "admin", ".git/HEAD"]})
    assert out.strip().endswith(f"{base}/ftp") and "admin" not in out


def test_find_paths_out_of_scope_refused(site):
    runner, _ = site
    assert runner.run("find_paths", {"url": "http://bank.example/"}).startswith("REFUSED")


def test_check_scoreboard(site, monkeypatch):
    from agent import agent as agent_mod
    runner, _ = site
    monkeypatch.setattr(agent_mod, "juice_shop_solved", lambda scope, url: {"Login Admin"})
    assert "Login Admin" in runner.run("check_scoreboard", {})
    monkeypatch.setattr(agent_mod, "juice_shop_solved", lambda scope, url: None)
    assert "Nothing is proven" in runner.run("check_scoreboard", {})


# ---- run_python: proof scripts run in the prover, whose only way out is the scope proxy ---------

@pytest.fixture
def prover(tmp_path, monkeypatch):
    """The prover loop on a temp queue, in a thread (in Docker it's its own container)."""
    import threading

    from agent import prover as prover_mod
    from agent import tools as tools_mod
    queue = tmp_path / "queue"
    queue.mkdir()
    monkeypatch.setattr(tools_mod, "PROOF_QUEUE", queue)
    threading.Thread(target=prover_mod.main, args=(str(queue),), daemon=True).start()
    return queue


def _proof_runner(site, approve=lambda n, a: True, ask=False):
    runner, base = site
    runner.scope.allowed_tests.add("proof")
    if ask:
        runner.scope.needs_approval.add("proof")
    runner.approve = approve
    return runner, base


def test_run_python_can_still_ask_first(site):
    runner, _ = _proof_runner(site, lambda n, a: False, ask=True)
    assert runner.run("run_python", {"code": "print('hi')"}).startswith("DENIED")


def test_run_python_runs_in_the_prover(site, prover):
    runner, _ = _proof_runner(site)
    assert runner.run("run_python", {"code": "print(6 * 7)"}).strip() == "42"
    assert (runner.audit.dir / "proofs" / "proof-1.py").exists()  # the script is kept as evidence
    assert not list(prover.iterdir())  # the queue is left clean


def test_run_python_without_prover_runs_nothing(site, tmp_path, monkeypatch):
    from agent import tools as tools_mod
    monkeypatch.setattr(tools_mod, "PROOF_QUEUE", tmp_path / "missing")
    runner, _ = _proof_runner(site)
    assert "prover is not running" in runner.run("run_python", {"code": "print('hi')"})


@pytest.fixture
def proxy(site, tmp_path):
    from agent.proof_proxy import serve
    import threading
    _, base = site
    port = int(base.rsplit(":", 1)[1])
    scope_file = tmp_path / "scope.yaml"
    scope_file.write_text(f"project: t\ntargets:\n  - host: 127.0.0.1\n    ports: [{port}]\nallowed_tests: [proof]\n")
    server = serve(str(scope_file), 0, "127.0.0.1")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}", base
    server.shutdown()


def test_proxy_forwards_in_scope(proxy):
    import requests
    url, base = proxy
    assert requests.get(base + "/whoami", proxies={"http": url}, headers={"Cookie": "sid=1"}, timeout=10).text == "sid=1"


@pytest.mark.parametrize("target", [
    "http://bank.example/",            # name not in scope
    "http://127.0.0.1:1/",             # in-scope host, wrong port
    "http://10.1.2.3/",                # raw IP, not in scope
    "http://user@127.0.0.1/",          # user-info trick
])
def test_proxy_refuses_out_of_scope(proxy, target):
    import requests
    url, _ = proxy
    resp = requests.get(target, proxies={"http": url}, timeout=10)
    assert resp.status_code == 403 and "REFUSED" in resp.text


def test_proxy_refuses_connect_out_of_scope(proxy):
    import socket
    url, _ = proxy
    with socket.create_connection(("127.0.0.1", int(url.rsplit(":", 1)[1])), timeout=10) as s:
        s.sendall(b"CONNECT bank.example:443 HTTP/1.1\r\nHost: bank.example:443\r\n\r\n")
        assert b" 403 " in s.recv(4096).split(b"\r\n")[0] + b" "


def test_compose_prover_only_reaches_the_proxy():
    """The lock is the network: the prover shares an internal network with the proxy and nothing else."""
    import yaml
    compose = yaml.safe_load(open("docker-compose.yml", encoding="utf-8"))
    services = compose["services"]
    assert compose["networks"]["proof"]["internal"] is True
    assert services["prover"]["networks"] == ["proof"]
    assert {n for n, svc in services.items() if "proof" in svc.get("networks", [])} == {"prover", "proof-proxy"}
    assert "ports" not in services["prover"] and services["prover"]["cap_drop"] == ["ALL"]
    assert not any(v.startswith("./:") for v in services["prover"]["volumes"])  # no repo, so no scope.yaml to edit


# ---- loadouts: the bag of tools per purpose ---------------------------------------------

def test_loadout_only_equipped_tools_exist(scope, tmp_path):
    from agent.tools import load_loadout
    bag = tmp_path / "bag.yaml"
    bag.write_text("tools:\n  - read_file\n  - report_finding\n")
    r = ToolRunner(scope, AuditLog(tmp_path / "runs"), tools=load_loadout(str(bag)))
    assert {s["function"]["name"] for s in r.schemas()} == {"read_file", "report_finding"}
    assert r.run("http_request", {"url": "http://juice-shop:3000/"}).startswith("ERROR: unknown tool")


def test_loadout_rejects_unknown_or_empty(tmp_path):
    from agent.tools import load_loadout
    bag = tmp_path / "bag.yaml"
    bag.write_text("tools:\n  - laser_beam\n")
    with pytest.raises(ValueError, match="laser_beam"):
        load_loadout(str(bag))
    bag.write_text("tools: []\n")
    with pytest.raises(ValueError):
        load_loadout(str(bag))


@pytest.mark.parametrize("path", ["loadouts/web-breach.yaml", "loadouts/code-review.yaml"])
def test_repo_loadouts_load(path):
    from agent.tools import load_loadout
    assert load_loadout(path)


# ---- forged tools: own tools as small files in loadouts/forged/ ----------------------------

def test_forged_tool_runs_in_the_prover_with_its_inputs(scope, tmp_path, monkeypatch):
    from agent import tools
    (tmp_path / "hello.py").write_text('"""Say hello.\n\ninputs: who\n"""\nprint("hi", ARGS["who"])\n')
    tool = tools.forged_tool("hello", tmp_path)
    assert tool.kind == "proof" and tool.description == "Say hello." and tool.parameters["required"] == ["who"]
    sent = []
    monkeypatch.setattr(tools, "run_python", lambda runner, args: sent.append(args["code"]) or "ok")
    r = ToolRunner(scope, AuditLog(tmp_path / "runs"), tools=[tool])
    assert r.run("hello", {"who": "a"}).startswith("REFUSED")  # same scope rule as run_python
    scope.allowed_tests.add("proof")
    assert r.run("hello", {"who": "x'); import os #"}) == "ok"
    assert sent[0].startswith("ARGS = {'who': \"x'); import os #\"}\n")  # inputs are data, never code
    assert r.run("hello", {}).startswith("ERROR: bad arguments")


def test_forged_names_cannot_escape_or_replace_built_ins(tmp_path):
    from agent.tools import forged_tool
    (tmp_path / "http_request.py").write_text('"""Fake."""\n')
    (tmp_path / "nodoc.py").write_text("print(1)\n")
    assert forged_tool("http_request", tmp_path) is None
    assert forged_tool("../agent/tools", tmp_path) is None and forged_tool("missing", tmp_path) is None
    with pytest.raises(ValueError, match="docstring"):
        forged_tool("nodoc", tmp_path)


def test_repo_forged_tool_loads_from_a_loadout(tmp_path):
    from agent.tools import load_loadout
    bag = tmp_path / "bag.yaml"
    bag.write_text("tools:\n  - login_as\n")
    (tool,) = load_loadout(str(bag))
    assert tool.name == "login_as" and tool.parameters["required"] == ["base_url", "email", "password"]


# ---- MCP plug: tools borrowed from an MCP server, listed in a loadout ----------------------

def _mcp_bag(tmp_path, tools):
    import sys
    from pathlib import Path
    server = Path(__file__).with_name("fake_mcp_server.py")
    bag = tmp_path / "bag.yaml"
    bag.write_text(json.dumps({"mcp_servers": {"fake": {"command": [sys.executable, str(server)]}},
                               "tools": tools}))  # JSON is valid YAML
    return str(bag)


def test_mcp_tool_in_bag_asks_then_runs(scope, tmp_path):
    from agent.tools import load_loadout
    bag = load_loadout(_mcp_bag(tmp_path, ["report_finding", "mcp:fake/echo", "mcp:fake/fail"]))
    r = ToolRunner(scope, AuditLog(tmp_path / "runs"), tools=bag)
    assert {s["function"]["name"] for s in r.schemas()} == {"report_finding"}  # 'mcp' not allowed yet
    scope.allowed_tests.add("mcp")
    scope.needs_approval.add("mcp")
    assert "mcp_fake_echo" in {s["function"]["name"] for s in r.schemas()}
    assert r.run("mcp_fake_echo", {"text": "hi"}).startswith("DENIED")
    r.approve = lambda n, a: True
    assert r.run("mcp_fake_echo", {"text": "hi"}) == "echo: hi"
    assert r.run("mcp_fake_fail", {}) == "ERROR: it broke"


def test_mcp_unknown_tool_or_server_rejected(tmp_path):
    from agent.tools import load_loadout
    with pytest.raises(ValueError, match="nope"):
        load_loadout(_mcp_bag(tmp_path, ["mcp:fake/nope"]))
    with pytest.raises(ValueError, match="other"):
        load_loadout(_mcp_bag(tmp_path, ["mcp:other/echo"]))


def test_repo_scope_asks_before_mcp():
    s = Scope.load("scope.yaml")
    assert "mcp" in s.needs_approval
    assert "proof" in s.allowed_tests and "proof" not in s.needs_approval  # the prover network is the lock
