---
title: 2026-12-10 recruiter overview
type: log
tags: [note, security, ai]
date: 2026-12-10
created: 2026-12-10
updated: 2026-12-10
status: seed
---

# 2026-12-10 recruiter overview

## Goal

A short overview of the lab for a recruiter or hiring manager, tying it to where software
engineering is heading (agents, harnesses, evals).

## What was done

- Wrote `docs/OVERVIEW.md`: an architecture diagram first, then the eval story (a run counts only
  when the referee proves a breach), a table mapping the lab to the field's vocabulary, the
  engineering practices, how the second brain is part of the project, and an honest status with the trust ceiling.
- Added a "Reviewing this project?" link at the top of the README.
- Later the same day, at my request, the overview became the README itself, so it is the first
  thing GitHub shows. The old README (folders, quick start, model sizes) moved to
  `docs/GETTING_STARTED.md`, with its quick start fixed for a CPU-only PC (plain compose,
  `qwen3:4b`); `docs/OVERVIEW.md` was removed so the overview lives in one file.

- Item 4 of the plan: added "What a clean pass means (and what it doesn't)" to the README. A win
  is strong evidence (the app handed over a marker); a clean pass is bounded by what the agent
  tried and by where markers sit, so it raises confidence but is no certificate.

## Decisions (and why)

- First a separate page linked from the README, to keep the README as the setup manual; then
  changed to the overview *being* the README, because a visitor should land on it with no click.
  Setup stays whole in its own page, so neither document mixes pitch and manual.
- The proven-breach referee is the centrepiece, framed as a verifiable reward: the lab's
  [[expert-iteration]] loop is the simplest form of training on one.
- No result is claimed: no proven breach yet, the frame runs end to end.

## Open questions / next steps

- Next: trade-off stories (item 5).

## Connections

- [[ai-security-lab-project]]: the project this overview presents
- [[expert-iteration]]: the training idea the eval story maps to
