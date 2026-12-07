---
title: 2026-11-30 juice shop baseline run
type: log
tags: [note, security, ai]
date: 2026-11-30
created: 2026-11-30
updated: 2026-11-30
status: seed
---

# 2026-11-30 juice shop baseline run

## Goal

One clean agent run against OWASP Juice Shop on the laptop with `qwen3:0.6b`, to prove the whole
pipeline reaches a real target. Fix the report bug from [[2026-11-29-laptop-sandbox-proven]]
first, so the report only claims breaches that are proven.

## What was done

- **Report fix** (`agent/agent.py`, `agent/__main__.py`, `tests/test_report.py`):
  - The agent reads Juice Shop's scoreboard (`/api/Challenges/`) before and after the run. The
    report's "Proven breaches" section lists only challenges newly solved in between. If the
    scoreboard can't be read, the report says nothing is proven. The check goes through the scope
    guard like every tool.
  - The model's own summary and findings now sit under headings marked "unverified", and the
    model's `verified` flag reads "Model says verified".
  - `<think>...</think>` notes (and an unclosed `<think>`) are stripped from the report.
- **Target up:** Claude started `juice-shop` and the toolbox; I ran `docker compose up -d ollama`
  and the `qwen3:0.6b` pull myself (Claude's safety filter blocks those).
- **The run** `20261130-200920-d67755`, `--auto-deny`, about 11 minutes, 2 steps:
  - The scope guard **allowed** Juice Shop and **refused** a malformed host (`juice-shop:3000`
    passed as the host name to `port_scan`).
  - Both `sqli_test` calls were denied (approval needed, auto-deny on).
  - `nuclei_scan` ran and timed out after 600 s: it ate 10 of the 11 minutes.
  - The model then "reported" an SQL injection and broken access control from the tests that were
    denied. Pure invention, now clearly labelled unverified.
  - Its final summary started with a long `<think>` block; the report shows none of it.
- **Result: no breach proven.** The first version of the check said 3 proven breaches. They were
  Juice Shop challenges that nuclei solved just by visiting pages: Error Handling, Exposed Metrics
  (`/metrics`), Security Policy (`security.txt`). Those are the "weak header" kind of result I
  don't count, so the check was tightened (below) and the report regenerated: 0 proven breaches.

- **Merged** as PR #13: the laptop step of M3 is hit (clean run, scoreboard-verified, 0 proven
  breaches).
- **Both new bugs fixed** on the branch `claude/fix-slow-scan-and-host-port`: nuclei now stops
  after 180 s and hands back what it found so far, instead of blocking for 600 s with nothing; and
  `port_scan` splits `juice-shop:3000` into host and port before the scope guard checks it. Tests
  added (54 pass).
- **Two product-vision features written down** on [[product-vision]]: the drop-in socket, and
  tools from three sources (built-in, custom, MCP connectors).

## Decisions (and why)

- **A breach is proven only by the scoreboard, never by the model.** The model's summary and
  findings stay in the report but are marked unverified. It's the referee's tally that counts,
  not the player's own claim.
- **Only breach-type challenges count:** categories Injection, Broken Access Control, Broken
  Authentication, Sensitive Data Exposure, Insecure Deserialization and XXE, at difficulty 2 or
  more. A scanner visiting public pages solves 1-star challenges by accident. This line is rough
  and marked as a shortcut in the code; the M8 win-checker should refine it.
- **A slow tool returns partial results, it never blocks the run.** A stuck scanner wasted 10 of
  11 minutes; a capped run with some results is worth more than a long wait with none.
- **The drop-in is a general socket, not just "the target".** It's what the agent acts on (tools
  are what it acts with): a target, repo, website, dataset, database, API, game or another agent.
  Each drop-in brings its own win-condition, so the same agent, tools and sandbox do a different
  job when it's swapped. Juice Shop's scoreboard is the first win-checker of that kind.
- **Tools come from three sources:** built-in, user-built custom, and off-the-shelf MCP servers,
  all behind the scope guard.

## Open questions / next steps

- ~~`nuclei_scan` takes 10 minutes and times out~~ and ~~the model passes `host:port` as the
  host~~: both fixed (see above), waiting for their PR to merge.
- Design a drop-in format: one package with the environment, its scope entries and its
  win-checker. The Juice Shop scoreboard check is the first piece to move into it.
- The tiny model invents findings from denied tools. Expected at 0.6b; the report already
  labels them, and the baseline on a bigger model will tell how much is the model.
- The scoreboard can't tell who solved a challenge: me clicking around the app during a run
  would count. Don't use the app by hand during a run.
- **Fixed after the PR:** semgrep in CI flagged the scoreboard check's plain-`http` request
  (fine here: Juice Shop only speaks http, on the internet-less lab network), so it's marked as
  an accepted exception. Semgrep inside the toolbox also crashed on start (`pkg_resources`
  missing), which broke the agent's `code_scan` tool; the toolbox now installs `setuptools<81`.
  Rebuild it with `docker compose up -d --build toolbox`.
- Next: M3 on the HOME PC, the first real baseline score.

## Connections

- [[roadmap]]: the laptop step of M3 is done
- [[product-vision]]: the drop-in socket and the three tool sources were added there
- [[defense-in-depth]]: the scope guard allowed the real target and refused a bad host in the same run
- [[2026-11-29-laptop-sandbox-proven]]: the session that found the report bug
