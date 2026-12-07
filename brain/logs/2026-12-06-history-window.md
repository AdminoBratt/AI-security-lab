---
title: 2026-12-06 history and transcript windows
type: log
tags: [note, software-engineering, ai]
date: 2026-12-06
created: 2026-12-06
updated: 2026-12-06
status: seed
---

# 2026-12-06 history and transcript windows

## Goal

Keep building what doesn't need the HOME PC or new 21st fetches: a History window that shows
every past run and whether it proved a breach, so I can see if a bigger or trained model does better.

## What was done

- **History (H)** in `ui/`: bars of proven breaches per model ("1 of 3 proved a breach"), then the
  runs, newest first, each with its proof, model, steps, task and whether it became training data.
  "Report" opens that run's report in the Report window; "Back to the latest run" returns.
- The data comes straight from the run folders: the dev server reads `runs/<id>/audit.jsonl` and
  `reports/report-<id>.md`. It works without the bridge, so old command-line runs show up too.
- **Transcript (L)**: every step of one run: what the model thought (its `<think>` notes), what it
  said, which tool it called with which arguments, and what came back, including refusals by the
  scope guard. It follows the run opened from History, else the live run, else the newest one. It
  reads the audit log, so it fills in while a run is still going.
- In the online preview History shows three sample rows and Transcript the scripted sample run: the two real `qwen3:0.6b` runs from 2026-12-03
  (no breach) and one example of a proven run.

## Decisions (and why)

- **"Training data: yes" uses the training filter's own rule**: a challenge newly solved on the
  scoreboard, plus a saved transcript. One rule, so the screen and `training/prepare_dataset.py`
  can't disagree.
- **Long windows scroll inside** instead of running off the screen.
- **A half-written log line is skipped**, so a run that is still going (or was killed) can't break
  the list.
- Report ids from the screen are checked as plain names, so nothing outside `reports/` can be read.

## Open questions / next steps

- First real run from the screen on the HOME PC; it will then appear in History by itself.
- Metrics, Train and Forge windows next; the Circular Navigation Bar on 2026-12-07.

## Connections

- [[2026-12-06-connect-screen-to-lab]]: the bridge that starts the runs listed here
- [[ai-security-lab-architecture]]: History reads `runs/` and `reports/` through the dev server
