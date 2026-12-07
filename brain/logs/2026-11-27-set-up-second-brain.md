---
title: 2026-11-27 set up second brain and data plan
type: log
tags: [note, knowledge-management]
date: 2026-11-27
created: 2026-11-27
updated: 2026-11-27
status: evergreen
---

# 2026-11-27 set up second brain and data plan

## Goal

Give every new Claude Code session the full picture of this project and my notes, so I never
have to re-explain the system.

## What was done

All merged to `main` through PRs #1 to #3; PR #4 holds the dataset work and this wrap-up.

- **PR #1, the second brain.** Created `brain/` with folders for sources, wiki pages, maps and
  logs; the rules in [[CONVENTIONS]] and templates in `brain/templates/`; a root `CLAUDE.md` that
  every session reads; `scripts/check_brain.py`, which checks the rules in CI; Obsidian settings
  with a colour-coded graph; the `/brain-ingest`, `/brain-ask`, `/brain-lint` and `/brain-log`
  commands, modelled on Evgeni Rusev's Obsidian + Claude Code article; the project hub
  [[ai-security-lab-project]]; the [[ai-security-lab-architecture]] page; and a standing rule
  that the brain updates itself at the end of every session. Also fixed the gitleaks CI check,
  which couldn't read PR commits.
- **PR #2, the roadmap.** Moved the roadmap doc into the brain as [[roadmap]], with a live
  Status table. The hub and README now link to it instead of copying it.
- **PR #3, working preferences.** Added [[working-preferences]], which `CLAUDE.md` imports so
  every session loads it.
- **PR #4, datasets.** Set up dataset cards (a template and the [[datasets]] catalog) and judged
  four Kaggle datasets: [[cybersecurity-attack-dataset-kaggle]] and
  [[cybersecurity-attacks-defense-2026-kaggle]] are `reference`;
  [[cybersecurity-threat-detection-kaggle]] and [[cybersecurity-honeypot-attacks-kaggle]] are
  `reject`. Added [[data-sources]]: where to find better data, and the expert-iteration loop.
- Added starter idea pages, e.g. [[defense-in-depth]] and [[inversion]].

## Decisions (and why)

- **The brain lives in the lab repo, not a separate one.** One clone gives a session both the
  code and the knowledge, and `CLAUDE.md` is read automatically from the repo root.
- **One flat `wiki/` folder, domains as tags** (the article uses a subfolder per domain). Tags
  colour the graph just as well, and a page that spans two domains doesn't have to pick one.
- **Full texts stay off GitHub** (`sources/raw/` is gitignored): they're big and copyrighted.
- **The roadmap lives in the brain, not a separate doc.** One copy, next to the code, that every
  session updates as milestones move. The hub and README link to it instead of repeating it.
- **Training data comes mainly from the lab's own winning runs.** Public datasets mostly describe
  attacks or record network traffic; none of the four checked records proven breaches of web
  apps. The breach gym loop on [[data-sources]] makes exactly that data.
- **Plain Markdown with wikilinks.** Works in Obsidian (open `brain/` as a vault), on GitHub and
  for Claude, with no special tool needed.

## Open questions / next steps

- **Next session, on the HOME PC:** start the sandbox, run `scripts/check_isolation.sh`, download
  a model sized for the GPU, run the agent on Juice Shop about three times, and record the
  baseline with `eval/score.py` (roadmap M3). Tell Claude the GPU model and VRAM first.
- Pick the pilot project to test after the practice apps.
- Keep sending datasets to judge; look for ones with real web requests and responses or
  step-by-step CTF solutions.
- Write [[threat-modeling]].

## Connections

- [[index]]: where this log is listed
- [[ai-security-lab-project]]: the hub, updated with this session's decisions
- [[roadmap]]: current focus and blocker updated
