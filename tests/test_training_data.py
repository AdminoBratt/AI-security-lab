"""M8 filter: only runs whose win check proved a breach become training data, in the HF tool-call chat format."""

from __future__ import annotations

import json

from training import prepare_dataset as pd

TOOLS = [{"type": "function", "function": {"name": "http_request", "parameters": {"type": "object"}}}]


def _run(runs, name, proof_event, findings=()):
    d = runs / name
    d.mkdir(parents=True)
    messages = [
        {"role": "system", "content": "sys"},
        {"role": "user", "content": "Assess juice-shop"},
        {"role": "assistant", "content": "", "tool_calls": [{"id": "1", "type": "function", "function": {
            "name": "http_request", "arguments": json.dumps({"url": "http://juice-shop:3000/rest/user/login",
                                                             "body": "password=hunter2secret"})}}]},
        {"role": "tool", "tool_call_id": "1", "name": "http_request", "content": f"200 OK {name}"},
        {"role": "assistant", "content": "Logged in as admin."},
    ]
    (d / "transcript.json").write_text(json.dumps(messages))
    (d / "tools.json").write_text(json.dumps(TOOLS))
    (d / "findings.json").write_text(json.dumps(list(findings)))
    events = [{"kind": "run_start"}] + ([proof_event] if proof_event else [])
    (d / "audit.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events))


def test_only_proven_breaches_are_kept(tmp_path):
    runs = tmp_path / "runs"
    _run(runs, "won", {"kind": "proof", "scoreboard_readable": True, "newly_solved": ["Login Admin"]})
    # The model flagged a "critical" finding, but the scoreboard shows nothing: does not count.
    _run(runs, "flagged-only", {"kind": "proof", "scoreboard_readable": True, "newly_solved": []},
         findings=[{"title": "SQL injection", "severity": "critical", "verified": True}])
    _run(runs, "unreadable", {"kind": "proof", "scoreboard_readable": False, "newly_solved": []})
    _run(runs, "crashed", None)

    examples = pd.from_transcripts(runs)
    assert [e["messages"][3]["content"] for e in examples] == ["200 OK won"]
    assert examples[0]["tools"] == TOOLS
    # Arguments become a dict, the shape Hugging Face chat templates expect.
    assert examples[0]["messages"][2]["tool_calls"][0]["function"]["arguments"]["url"].endswith("/login")


def test_dataset_file_is_chat_with_tools_and_scrubbed(tmp_path):
    runs = tmp_path / "runs"
    _run(runs, "won", {"kind": "proof", "newly_solved": ["Login Admin"]})
    out = tmp_path / "data"
    assert pd.main(["--runs", str(runs), "--out", str(out)]) == 0
    rows = [json.loads(line) for f in ("train.jsonl", "test.jsonl") for line in (out / f).read_text().splitlines()]
    assert len(rows) == 1 and set(rows[0]) == {"messages", "tools"}
    assert "hunter2secret" not in json.dumps(rows[0])


def test_no_proven_runs_means_no_dataset(tmp_path):
    runs = tmp_path / "runs"
    _run(runs, "flagged-only", {"kind": "proof", "newly_solved": []})
    assert pd.main(["--runs", str(runs), "--out", str(tmp_path / "data")]) == 1
