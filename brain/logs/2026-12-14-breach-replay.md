---
title: 2026-12-14 breach replay for a README GIF
type: log
tags: [note, security, ai]
date: 2026-12-14
created: 2026-12-14
updated: 2026-12-14
status: seed
---

# 2026-12-14 breach replay for a README GIF

## Goal

Show the first proven breach (the 2026-12-13 colibri run on Juice Shop) as a crisp ~15-second GIF in the
README, without waiting through a 30-minute live run each time we record.

## What was done

- The Transcript window (L) can now **replay** a saved run: its steps appear one by one, the whole run in
  a chosen length (5, 15, 30 or 60 seconds), then the verdict shows ("Breach proven" plus what the win
  check confirmed). Pause and Play stop and go on.
- History (H) has a **Replay** button on every run, next to Report.
- How to record the GIF is in `docs/DESIGN_PIPELINE.md`, "Replay a run (for a GIF)".

## Decisions (and why)

- **Replay a saved run, not a sped-up screen recording.** The same run plays back the same way every
  time, so the GIF can be re-recorded after any look change with no new 30-minute run.
- **Reuse the Transcript window**, no second screen. It already reads `runs/<id>/audit.jsonl`, so replay
  is only a timer that shows the steps a few at a time. No scrubbing timeline: nobody needs it for a GIF.

## Open questions / next steps

- On the HOME PC: replay the 2026-12-13 run (`runs/20261213-123945-0fcbca`), record it, save it as
  `docs/replay.gif` and put it at the top of the README.

## Connections

- [[2026-12-13-colibri-first-local-breach]]: the run this replays
- [[ai-security-lab-project]]: the project hub
