---
title: 2026-12-06 train window
type: log
tags: [note, software-engineering, ai]
date: 2026-12-06
created: 2026-12-06
updated: 2026-12-06
status: seed
---

# 2026-12-06 train window

## Goal

Show the expert-iteration loop on the screen (attack, keep proven runs, fine-tune, load the new
model), so after a HOME PC session I can see at once what is ready to train on.

## What was done

- **Train (T)** in `ui/`: a bar of runs kept as training examples (the same rule as History), the
  size of the training set that `training/prepare_dataset.py` last wrote (`training/data/`), and the
  four steps with the exact command for each.
- It shows commands rather than a Start button: training runs for hours on the HOME PC and the
  screen shouldn't start host programs.

## Decisions (and why)

- **The window says plainly that fine-tuning needs an NVIDIA card.** `train_qlora.py` uses Unsloth,
  which runs on NVIDIA; the HOME PC has an AMD Radeon RX 5700. Running the agent, keeping proven runs
  and loading a model work today; the fine-tune step needs a route chosen first (added to the open
  questions on [[ai-security-lab-project]]).

## Open questions / next steps

- Choose a fine-tuning route for the AMD card once there are proven runs to train on.
- Metrics and Forge windows are the last ones left.

## Connections

- [[2026-12-06-history-window]]: the same "kept" rule, shown per run
- [[roadmap]]: M5 and M8, which this window walks through
