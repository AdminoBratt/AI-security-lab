---
title: 2026-12-03 cleanup of dead code and stale notes
type: log
tags: [note, security, ai]
date: 2026-12-03
created: 2026-12-03
updated: 2026-12-03
status: seed
---

# 2026-12-03 cleanup of dead code and stale notes

## Goal

Before the HOME PC work, remove code and notes that later decisions made wrong or useless, so
the repo and the brain describe the lab as it is now.

## What was done

- Checked the old in-Python network guard for `run_python`: `agent/proof_guard.py` and its tests
  were already deleted by the network-lock change ([[2026-12-03-run-python-network-lock]]). No
  code, test or comment still relies on it; `scope.yaml` and `agent/tools.py` already describe the
  prover lock.
- Deleted `scripts/check_isolation.sh`, a one-line shim "kept for old instructions". Every
  current guide runs `scripts/check_isolation.py`, which works in PowerShell and Git Bash too.
- Fixed current-state lines that still told the old story: the project hub's focus and two
  decisions (the proof tool that "asks the operator every time", the 2026-11-30 "full
  command-center" layout), the roadmap's TL;DR, M6 row, "Blocked on" and next step, and a
  product-vision line that still listed MCP as "later".
- Confirmed `docs/design/agent-lab-hud.html` is the only design file the repo points to.

## Decisions (and why)

- **Logs stay as written.** They are dated history; a later log says what changed. Only pages
  that describe the present (hub, roadmap, vision) were corrected.
- **ZAP and the headless browser stay as "only if runs show the need".** That note is still the
  decision, not dead scaffolding; there was no code for either to remove.
- **The design mockup is left alone.** Its example tools (ZAP, a headless browser) and its
  "Command Center" tab title are sample content in a mockup, not claims about the lab.

## Open questions / next steps

- On the HOME PC: `git pull`, rebuild, `python scripts/check_isolation.py`, then the first
  baseline with the new tools ([[roadmap]]).

## Connections

- [[ai-security-lab-project]]: its focus and decisions were brought up to date
- [[roadmap]]: status lines corrected
