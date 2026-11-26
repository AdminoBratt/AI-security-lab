"""Score an agent run against a list of known weaknesses.

  python eval/score.py runs/<run-id>/findings.json eval/juice_shop_expected.yaml --label base-qwen3-8b

Prints recall (how many known bugs were found) and how many findings matched
nothing known (review those by hand: some are noise, some may be real).
Appends the result to eval/history.csv, so you can compare models over time.
"""

from __future__ import annotations

import argparse
import csv
import json
import time
from pathlib import Path

import yaml


def score(findings: list[dict], expected: list[dict]) -> dict:
    texts = [(f.get("title", "") + " " + str(f.get("evidence", "")) + " " + str(f.get("target", ""))).lower()
             for f in findings]
    found, matched_findings = [], set()
    for item in expected:
        kws = [k.lower() for k in item["keywords"]]
        hits = [i for i, t in enumerate(texts) if any(k in t for k in kws)]
        if hits:
            found.append(item["id"])
            matched_findings.update(hits)
    total = len(expected)
    return {
        "found": found,
        "missed": [e["id"] for e in expected if e["id"] not in found],
        "recall": round(len(found) / total, 3) if total else 0.0,
        "findings": len(findings),
        "unmatched_findings": len(findings) - len(matched_findings),
        "verified": sum(1 for f in findings if f.get("verified")),
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("findings", type=Path)
    p.add_argument("expected", type=Path)
    p.add_argument("--label", default="", help="e.g. model name and version")
    p.add_argument("--history", type=Path, default=Path("eval/history.csv"))
    a = p.parse_args(argv)

    findings = json.loads(a.findings.read_text(encoding="utf-8"))
    expected = yaml.safe_load(a.expected.read_text(encoding="utf-8"))["expected"]
    result = score(findings, expected)
    print(json.dumps(result, indent=2))

    new = not a.history.exists()
    with a.history.open("a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["date", "label", "run", "recall", "findings", "unmatched", "verified"])
        w.writerow([time.strftime("%Y-%m-%d %H:%M"), a.label, a.findings.parent.name, result["recall"],
                    result["findings"], result["unmatched_findings"], result["verified"]])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
