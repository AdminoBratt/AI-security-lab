"""The model gateway adds the saved key and forwards chat requests only to saved endpoints.
A stub stands in for the hosted model, so no real key or internet is needed."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from agent import model_gateway, ui_bridge
from agent.llm import LLMClient
from agent.model_config import ModelConfig

seen: dict = {}


class Provider(BaseHTTPRequestHandler):  # the stand-in for Claude's API
    def log_message(self, *args):
        pass

    def do_POST(self):
        seen.update(path=self.path, auth=self.headers["Authorization"],
                    body=json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
        out = json.dumps({"choices": [{"message": {"role": "assistant", "content": "hello"}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)


def serve(handler) -> str:
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}"


@pytest.fixture
def lab(tmp_path, monkeypatch):
    saved = tmp_path / "hosted_models.json"
    monkeypatch.setattr(model_gateway, "HOSTED", saved)
    monkeypatch.setattr(ui_bridge, "BOX", tmp_path)
    provider, gateway = serve(Provider), serve(model_gateway.Handler)
    ask = lambda name: LLMClient(ModelConfig(name=name, backend="openai", base_url=gateway)).chat(  # noqa: E731
        [{"role": "user", "content": "hi"}])
    return saved, provider, ask


def test_url_rule_allows_this_machine_over_http_but_not_elsewhere():
    ok = model_gateway.URL.fullmatch
    assert ok("http://host.docker.internal:8000/v1")  # a local model server on the host (e.g. colibri)
    assert ok("http://localhost:8000/v1") and ok("https://api.anthropic.com/v1")
    assert not ok("http://evil.example.com/v1")       # arbitrary external host stays http-blocked
    assert not ok("http://169.254.169.254/latest")    # cloud metadata stays blocked


def test_key_is_added_by_the_gateway(lab):
    saved, provider, ask = lab
    saved.write_text(json.dumps([{"name": "claude-sonnet-5-5", "url": provider + "/v1", "key": "sk-test"}]))
    assert ask("claude-sonnet-5-5")["content"] == "hello"
    assert seen["path"] == "/v1/chat/completions" and seen["auth"] == "Bearer sk-test"
    assert seen["body"]["model"] == "claude-sonnet-5-5"


def test_missing_key_unknown_model_and_plain_http_are_refused(lab):
    saved, provider, ask = lab
    saved.write_text(json.dumps([{"name": "nokey", "url": provider, "key": ""},
                                 {"name": "plain", "url": "http://evil.example/v1", "key": "sk-test"}]))
    with pytest.raises(RuntimeError, match="Add your key"):
        ask("nokey")
    with pytest.raises(RuntimeError, match="not a hosted model"):
        ask("qwen3:4b")
    with pytest.raises(RuntimeError, match="https"):
        ask("plain")


def test_bridge_routes_hosted_models_through_the_gateway(lab):
    saved, provider, _ = lab
    saved.write_text(json.dumps([{"name": "claude-sonnet-5-5", "url": provider, "key": "sk-test"},
                                 {"name": "nokey", "url": provider, "key": ""}]))
    cmd = ui_bridge.agent_cmd({"tools": ["browse"], "model": "claude-sonnet-5-5"})
    assert cmd[-4:] == ["--backend", "openai", "--base-url", "http://model-gateway:8890"]
    assert "sk-test" not in " ".join(cmd)  # the key never reaches the agent
    assert "--backend" not in ui_bridge.agent_cmd({"tools": ["browse"], "model": "qwen3:4b"})
    with pytest.raises(ValueError, match="Add your key"):
        ui_bridge.agent_cmd({"tools": ["browse"], "model": "nokey"})
