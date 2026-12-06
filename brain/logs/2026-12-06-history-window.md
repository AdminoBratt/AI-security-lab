---
title: 2026-12-06 history window
type: log
tags: [note, software-engineering, ai]
date: 2026-12-06
created: 2026-12-06
updated: 2026-12-06
status: seed
---

# 2026-12-06 history window

## Goal

Keep building what doesn't need the GPU PC or new 21st fetches: a History window that shows
every past run and whether it proved a breach, so I can see if a bigger or trained model does better.

## What was done

- **History (H)** in `ui/`: bars of proven breaches per model ("1 of 3 proved a breach"), then the
  runs, newest first, each with its proof, model, steps, task and whether it became training data.
  "Report" opens that run's report in the Report window; "Back to the latest run" returns.
- The data comes straight from the run folders: the dev server reads `runs/<id>/audit.jsonl` and
  `reports/report-<id>.md`. It works without the bridge, so old command-line runs show up too.
- In the online preview it shows three sample rows: the two real `qwen3:0.6b` runs from 2026-12-03
  (no breach) and one example of a proven run.

## Decisions (and why)

- **"Training data: yes" uses the training filter's own rule**: a challenge newly solved on the
  scoreboard, plus a saved transcript. One rule, so the screen and `training/prepare_dataset.py`
  can't disagree.
- **A half-written log line is skipped**, so a run that is still going (or was killed) can't break
  the list.
- Report ids from the screen are checked as plain names, so nothing outside `reports/` can be read.

## Open questions / next steps

- First real run from the screen on the GPU PC; it will then appear in History by itself.
- Transcript and Metrics windows next; the Circular Navigation Bar on 2026-12-07.

## Connections

- [[2026-12-06-connect-screen-to-lab]]: the bridge that starts the runs listed here
- [[ai-security-lab-architecture]]: History reads `runs/` and `reports/` through the dev server
