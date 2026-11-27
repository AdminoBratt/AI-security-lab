---
title: 2026-11-27 set up second brain
type: log
tags: [note, knowledge-management]
date: 2026-11-27
created: 2026-11-27
updated: 2026-11-27
status: evergreen
---

# 2026-11-27 set up second brain

## Goal

Give every new Claude Code session the full picture of this project and my notes, so I never
have to re-explain the system.

## What was done

- Created `brain/` with folders for books, articles, wiki pages, maps and logs
- Wrote the rules in [[CONVENTIONS]] and templates in `brain/templates/`
- Added a `CLAUDE.md` at the repo root that tells every session to read the brain first
- Added `scripts/check_brain.py`, which checks the rules and runs in CI
- Added starter pages, e.g. [[ai-security-lab]] and [[defense-in-depth]]
- Added Obsidian vault settings with a colour-coded graph, highlight colours, a `sources/raw/`
  folder for full texts, and `/brain-ingest`, `/brain-ask`, `/brain-lint`, `/brain-log` commands,
  modelled on Evgeni Rusev's article on building a second brain with Obsidian and Claude Code

- Started dataset cards: a template, the [[datasets]] catalog, and the first card,
  [[cybersecurity-attack-dataset-kaggle]] (verdict `reference`)
- Added [[working-preferences]], imported by `CLAUDE.md` so every session loads it
- Moved the roadmap doc into the brain as [[roadmap]], with a live Status table

## Decisions (and why)

- **The brain lives in the lab repo, not a separate one.** One clone gives a session both the
  code and the knowledge, and `CLAUDE.md` is read automatically from the repo root.
- **One flat `wiki/` folder, domains as tags** (the article uses a subfolder per domain). Tags
  colour the graph just as well, and a page that spans two domains doesn't have to pick one.
- **Full texts stay off GitHub** (`sources/raw/` is gitignored): they're big and copyrighted.
- **The roadmap lives in the brain, not a separate doc.** One copy, next to the code, that every
  session updates as milestones move. The hub and README link to it instead of repeating it.
- **Plain Markdown with wikilinks.** Works in Obsidian (open `brain/` as a vault), on GitHub and
  for Claude, with no special tool needed.

## Open questions / next steps

- Which domains to grow first beyond security and psychology
- Write [[threat-modeling]]

## Connections

- [[index]]: where this log is listed
