---
title: 2026-12-07 real model list
type: log
tags: [note, software-engineering, ai]
date: 2026-12-07
created: 2026-12-07
updated: 2026-12-07
status: seed
---

# 2026-12-07 real model list

## Goal

Make one of the screen's edits real (frontend item 4 of [[2026-12-06-whats-left]]): the Character
should offer the models actually downloaded, not a fixed sample list, so Start never asks for a
model that isn't there.

## What was done

- The UI bridge asks the model server which models it has when it starts (Ollama's list, or an
  OpenAI-style server's list) and passes names and sizes to the screen.
- The Character's model picker shows those, with their size in GB, e.g. `qwen3:4b · 2.5 GB`. If the
  picked model isn't downloaded, it switches to the one in `model.yaml`. Offline, it keeps the
  sample list.
- The tool budget for a model not in the sample table is guessed from the size in its name
  (`3b`, `7b`, ...), since how many tools a model can juggle mostly follows its size.
- If the server can't be reached, the Character says so and shows the pull command.

## Decisions (and why)

- **The list is read once, when the bridge starts.** Like checking the pantry once before cooking:
  pulling a new model is rare, so restarting the bridge after a pull is simpler than polling.

## Open questions / next steps

- Next real edits: the Bag saving loadout files, and the Socket adding my own project through
  `scripts/add_target.py`.

## Connections

- [[2026-12-07-forge-own-tools]]: the same day's other screen work
- [[ai-security-lab-architecture]]: the UI bridge now also reads the model list
