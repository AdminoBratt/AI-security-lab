"""The report claims a breach only when Juice Shop's scoreboard proves it, and hides <think> notes."""

from __future__ import annotations

from agent import agent as agent_mod
from agent.agent import juice_shop_solved, strip_think, write_report
from agent.scope import Scope


def _scope(hosts):
    return Scope.from_dict({"project": "t", "targets": [{"host": h, "ports": [3000]} for h in hosts],
                            "allowed_tests": ["http"]})


def test_strip_think():
    assert strip_think("<think>secret plan</think>\nAll done.") == "All done."
    assert strip_think("Done.<think>cut off mid-thought") == "Done."
    assert strip_think(None) == ""


def test_scoreboard_out_of_scope_proves_nothing():
    assert juice_shop_solved(_scope(["dvwa"])) is None


def test_scoreboard_reads_solved(monkeypatch):
    class Resp:
        def json(self):
            return {"data": [
                {"name": "Login Admin", "category": "Injection", "difficulty": 2, "solved": True},
                {"name": "Exposed Metrics", "category": "Sensitive Data Exposure", "difficulty": 1, "solved": True},
                {"name": "Security Policy", "category": "Miscellaneous", "difficulty": 2, "solved": True},
                {"name": "Admin Section", "category": "Broken Access Control", "difficulty": 2, "solved": False}]}
    monkeypatch.setattr(agent_mod.requests, "get", lambda url, timeout: Resp())
    assert juice_shop_solved(_scope(["juice-shop"])) == {"Login Admin"}


def test_report_does_not_trust_model_claims(tmp_path):
    summary = "<think>I think I broke in</think>The target was breached successfully!"
    text = write_report(_scope(["juice-shop"]), [], summary, tmp_path, "r1", proven=[]).read_text()
    assert "<think>" not in text and "I think I broke in" not in text
    assert "## Proven breaches (0)" in text
    assert "## Model's summary (unverified)" in text


def test_report_lists_proven_breaches(tmp_path):
    text = write_report(_scope(["juice-shop"]), [], "", tmp_path, "r2", proven=["Login Admin"]).read_text()
    assert "## Proven breaches (1)" in text and "Login Admin" in text
