---
title: 2026-12-07 metrics window and instructions box
type: log
tags: [note, software-engineering, ai]
date: 2026-12-07
created: 2026-12-07
updated: 2026-12-07
status: seed
---

# 2026-12-07 metrics window and instructions box

## Goal

Keep building what needs neither the HOME PC nor a 21st fetch, from the frontend list in
[[2026-12-06-whats-left]]: the Metrics window and a box to type my own instructions.

## What was done

- **Metrics (M)**: the benchmark rows `eval/score.py` appends to `eval/history.csv`, newest last,
  each with a recall bar (the share of known Juice Shop bugs the findings mention) and its counts.
  The window says plainly that these are claims, not proof; proven breaches are in History.
- **Instructions box** in the Run window: what I type is sent to the agent as its task. The target
  and its win check are always added, so the agent knows what counts, and the scope guard still
  checks every step. Empty means the default "Attack it. Prove a breach."
- In the preview, Metrics shows the recall of the two real `qwen3:0.6b` runs from 2026-12-03
  (0 and 0.1); their other counts aren't in the repo, so they show as "-".

## Decisions (and why)

- **Recall and proven breaches stay in separate windows.** Recall only says the model mentioned a
  known bug; a breach counts only when the scoreboard proves it ([[working-preferences]], breach focus).

## Open questions / next steps

- `eval/history.csv` from the HOME PC is still not in the repo; once it is, Metrics shows the real rows.
- Tomorrow: Tooltip and Induction Button picks.

## Connections

- [[2026-12-07-menu-ring-and-bag-cards]]: the same day's look work
- [[product-vision]]: capability 8 (give it instructions and run it) now has its box
