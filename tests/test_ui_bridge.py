"""The screen-to-agent bridge: approvals pass through as y/n, the stop file kills the run,
and only known tool names reach the agent."""

from __future__ import annotations

import json
import sys
import threading
import time

import pytest
import yaml

from agent import ui_bridge

FAKE_AGENT = """
print("Run abc123 | project test", flush=True)
print("\\n*** APPROVAL NEEDED: sqli_test {}", flush=True)
ok = input("Allow this action? [y/N] ").strip() == "y"
print("ALLOWED" if ok else "DENIED", flush=True)
import time; time.sleep(float(__import__("sys").argv[1]))
"""


@pytest.fixture(autouse=True)
def box(tmp_path, monkeypatch):
    monkeypatch.setattr(ui_bridge, "BOX", tmp_path)
    return tmp_path


def answer_when_asked(box, msg: str) -> threading.Thread:
    def go():
        for _ in range(100):
            status = json.loads((box / "status.json").read_text()) if (box / "status.json").exists() else {}
            if status.get("state") == "asking":
                (box / msg[0]).write_text(msg[1])
                return
            time.sleep(0.05)
    t = threading.Thread(target=go)
    t.start()
    return t


@pytest.mark.parametrize("reply,expected", [('{"allow": true}', "ALLOWED"), ('{"allow": false}', "DENIED")])
def test_approval_reaches_the_agent(box, capsys, reply, expected):
    status = {}
    t = answer_when_asked(box, ("answer.json", reply))
    ui_bridge.run([sys.executable, "-c", FAKE_AGENT, "0"], status)
    t.join()
    out = capsys.readouterr().out
    assert expected in out
    assert status["run_id"] == "abc123" and status["state"] == "done"


def test_stop_kills_the_run(box):
    status = {}
    t = answer_when_asked(box, ("answer.json", '{"allow": false}'))
    killer = threading.Timer(1.0, lambda: (box / "stop").write_text(""))
    killer.start()
    started = time.monotonic()
    ui_bridge.run([sys.executable, "-c", FAKE_AGENT, "30"], status)
    t.join()
    assert status["state"] == "stopped" and time.monotonic() - started < 10


def test_only_known_tools_get_through(box):
    cmd = ui_bridge.agent_cmd({"tools": ["browse", "rm -rf /", "mcp:x/y", "login_as", "../x"], "task": "Attack juice-shop:3000"})
    assert yaml.safe_load((box / "loadout.yaml").read_text()) == {"tools": ["browse", "login_as"]}  # login_as is forged
    assert cmd[-2:] == ["--task", "Attack juice-shop:3000"]
    with pytest.raises(ValueError):
        ui_bridge.agent_cmd({"tools": ["nope"]})


def test_model_name_cannot_be_a_flag(box):
    assert ui_bridge.agent_cmd({"tools": ["browse"], "model": "qwen3:4b"})[-2:] == ["--model", "qwen3:4b"]
    assert "--model" not in ui_bridge.agent_cmd({"tools": ["browse"], "model": "--auto-approve"})


def test_add_scope_needs_i_own_this_and_a_plain_url(monkeypatch):
    ran = []
    monkeypatch.setattr(ui_bridge.subprocess, "run", lambda cmd, **kw: ran.append(cmd) or type("R", (), {"returncode": 0})())
    monkeypatch.setattr(ui_bridge, "lab_info", lambda: {"scope": {"targets": ["shop:8080"]}})
    status = {}
    ui_bridge.add_scope({"name": "shop", "url": "http://shop:8080", "own": "yes"}, status)
    ui_bridge.add_scope({"name": "shop", "url": "http://x --i-own-this", "own": "I own this"}, status)
    assert ran == [] and status["scope_note"].startswith("Not added")
    ui_bridge.add_scope({"name": "shop", "url": "http://shop:8080", "own": "I own this"}, status)
    assert ran[0][1:] == ["scripts/add_target.py", "shop", "--url", "http://shop:8080", "--i-own-this"]
    assert status["scope"] == {"targets": ["shop:8080"]} and status["scope_note"].startswith("Added")


def test_installed_models_from_ollama_or_nothing(monkeypatch):
    from agent.model_config import ModelConfig

    class Answer:
        def __init__(self, body):
            self.body = body

        def json(self):
            return self.body

    monkeypatch.setattr(ui_bridge.requests, "get", lambda url, timeout: Answer(
        {"models": [{"name": "qwen3:4b", "size": 2_500_000_000}]} if url.endswith("/api/tags") else {"data": [{"id": "m"}]}))
    assert ui_bridge.installed_models(ModelConfig()) == [{"name": "qwen3:4b", "gb": 2.5}]
    assert ui_bridge.installed_models(ModelConfig(backend="openai")) == [{"name": "m", "gb": None}]

    def down(url, timeout):
        raise ui_bridge.requests.ConnectionError("no server")
    monkeypatch.setattr(ui_bridge.requests, "get", down)
    assert ui_bridge.installed_models(ModelConfig()) == []


def test_socket_marker_becomes_the_runs_referee(box):
    cmd = ui_bridge.agent_cmd({"tools": ["browse"], "referee": [{"name": "Read bob's note", "marker": "CANARY-0123456789abcdef"}]})
    assert cmd[cmd.index("--referee") + 1] == str(box / "referee.yaml")
    assert "CANARY" not in " ".join(cmd)  # the marker stays out of the agent's task
    with pytest.raises(ValueError):
        ui_bridge.agent_cmd({"tools": ["browse"], "referee": [{"name": "x", "marker": "guessable"}]})
