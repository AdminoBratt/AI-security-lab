"""Build a fine-tuning dataset (chat format JSONL) from three kinds of sources.

  1. Agent runs that PROVED a breach:         runs/<run-id>/transcript.json (+ tools.json), kept only when the
                                              run's audit.jsonl "proof" event lists a newly solved challenge.
                                              Findings the model only flagged never count (the M8 filter).
  2. Simple task examples:                    JSONL lines {"instruction": ..., "input": ..., "output": ...}
  3. Vulnerable/fixed code pairs:             JSONL lines {"language", "cwe", "code_before", "code_after"}
     (convert CVEfixes / PrimeVul / BigVul into this shape first)

Output: training/data/train.jsonl and training/data/test.jsonl, one {"messages": [...], "tools": [...]} per line
(the Hugging Face chat format with tool calls; "tools" only on agent runs). train_qlora.py and train_cpu.py read it.
Runs on any PC (no GPU needed).

Example:
  python training/prepare_dataset.py --runs runs --tasks training/examples/seed_tasks.jsonl \
      --pairs my_cvefixes_pairs.jsonl --out training/data
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
from pathlib import Path

SYSTEM = ("You are a security testing assistant performing authorized tests of systems the "
          "operator owns. Find real, provable weaknesses and propose concrete fixes.")

# Strip things that look like real secrets before they end up inside model weights.
SECRET_PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S),
    re.compile(r"AKIA[0-9A-Z]{16}"),                        # AWS access key id
    re.compile(r"ghp_[A-Za-z0-9]{36}"),                     # GitHub token
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),                   # common API key shape
    re.compile(r"(?i)(password|passwd|secret|token|api[_-]?key)(\s*[:=]\s*)['\"]?[^\s'\",]{6,}"),
]


def scrub(text: str) -> str:
    for pat in SECRET_PATTERNS:
        text = pat.sub(lambda m: (m.group(1) + m.group(2) + "<REDACTED>") if m.lastindex and m.lastindex >= 2
                       else "<REDACTED>", text)
    return text


def scrub_messages(messages: list[dict]) -> list[dict]:
    out = []
    for m in messages:
        m = dict(m)
        if isinstance(m.get("content"), str):
            m["content"] = scrub(m["content"])
        if m.get("tool_calls"):  # arguments can carry secrets too (e.g. a run_python script)
            m["tool_calls"] = [{**c, "function": {**c["function"], "arguments": {
                k: scrub(v) if isinstance(v, str) else v for k, v in c["function"]["arguments"].items()}}}
                for c in m["tool_calls"]]
        out.append(m)
    return out


def proven(run_dir: Path) -> list[str]:
    """What the run's win check proved (challenges newly solved on the scoreboard). Empty = not a breach."""
    newly: list[str] = []
    audit = run_dir / "audit.jsonl"
    if audit.exists():
        for line in audit.read_text(encoding="utf-8").splitlines():
            event = json.loads(line) if line.strip() else {}
            if event.get("kind") == "proof":
                newly = event.get("newly_solved") or []
    return newly


def _hf_tool_calls(m: dict) -> dict:
    """Tool-call arguments as a dict, the shape Hugging Face chat templates expect (OpenAI servers send a string)."""
    if not m.get("tool_calls"):
        return m
    calls = []
    for c in m["tool_calls"]:
        fn = dict(c.get("function", {}))
        if isinstance(fn.get("arguments"), str):
            try:
                fn["arguments"] = json.loads(fn["arguments"] or "{}")
            except json.JSONDecodeError:
                fn["arguments"] = {"_unparsed": fn["arguments"]}
        calls.append({**c, "type": "function", "function": fn})
    return {**m, "tool_calls": calls}


def from_transcripts(runs_dir: Path) -> list[dict]:
    """Only runs whose win check proved a breach become training data: the expert-iteration filter."""
    examples = []
    for path in sorted(runs_dir.glob("*/transcript.json")):
        if not proven(path.parent):
            continue
        ex = {"messages": [_hf_tool_calls(m) for m in json.loads(path.read_text(encoding="utf-8"))],
              "source": "transcript"}
        tools = path.parent / "tools.json"
        if tools.exists():
            ex["tools"] = json.loads(tools.read_text(encoding="utf-8"))
        examples.append(ex)
    return examples


def from_tasks(path: Path) -> list[dict]:
    examples = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        user = row["instruction"] + (("\n\n" + row["input"]) if row.get("input") else "")
        examples.append({"messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user},
            {"role": "assistant", "content": row["output"]},
        ], "source": "task"})
    return examples


def from_pairs(path: Path) -> list[dict]:
    """Each vulnerable/fixed pair becomes two examples: find the bug, and write the fix."""
    examples = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        lang, cwe = row.get("language", "code"), row.get("cwe", "unknown CWE")
        before, after = row["code_before"], row["code_after"]
        examples.append({"messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Review this {lang} code for security vulnerabilities:\n\n```{lang}\n{before}\n```"},
            {"role": "assistant", "content": f"This code is vulnerable ({cwe}). A safe version:\n\n```{lang}\n{after}\n```"},
        ], "source": "pair-find"})
        examples.append({"messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"This {lang} code has a {cwe} vulnerability. Rewrite it safely:\n\n```{lang}\n{before}\n```"},
            {"role": "assistant", "content": f"```{lang}\n{after}\n```"},
        ], "source": "pair-fix"})
        # Also teach the model that FIXED code is not flagged, which reduces false positives.
        examples.append({"messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Review this {lang} code for {cwe}:\n\n```{lang}\n{after}\n```"},
            {"role": "assistant", "content": f"I don't see a {cwe} vulnerability in this version."},
        ], "source": "pair-clean"})
    return examples


def dedupe(examples: list[dict]) -> list[dict]:
    seen, out = set(), []
    for ex in examples:
        key = hashlib.sha256(json.dumps(ex["messages"], sort_keys=True).encode()).hexdigest()
        if key not in seen:
            seen.add(key)
            out.append(ex)
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--runs", type=Path, help="runs/ folder; only runs that proved a breach are used")
    p.add_argument("--tasks", type=Path, action="append", default=[], help="task JSONL (repeatable)")
    p.add_argument("--pairs", type=Path, action="append", default=[], help="code pair JSONL (repeatable)")
    p.add_argument("--out", type=Path, default=Path("training/data"))
    p.add_argument("--test-fraction", type=float, default=0.1)
    p.add_argument("--seed", type=int, default=42)
    a = p.parse_args(argv)

    examples: list[dict] = []
    if a.runs:
        examples += from_transcripts(a.runs)
    for t in a.tasks:
        examples += from_tasks(t)
    for pr in a.pairs:
        examples += from_pairs(pr)
    examples = dedupe([{**ex, "messages": scrub_messages(ex["messages"])} for ex in examples])
    if not examples:
        print("No examples found. Pass --runs, --tasks or --pairs.")
        return 1

    random.Random(a.seed).shuffle(examples)
    n_test = max(1, int(len(examples) * a.test_fraction)) if len(examples) > 1 else 0
    test, train = examples[:n_test], examples[n_test:]
    a.out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("train.jsonl", train), ("test.jsonl", test)):
        with (a.out / name).open("w", encoding="utf-8") as fh:
            for ex in rows:
                fh.write(json.dumps({k: ex[k] for k in ("messages", "tools") if k in ex}) + "\n")
    counts: dict[str, int] = {}
    for ex in examples:
        counts[ex["source"]] = counts.get(ex["source"], 0) + 1
    print(f"Wrote {len(train)} train / {len(test)} test examples to {a.out}  by source: {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
