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

## Decisions (and why)

- A separate page linked from the top of the README, not a rewritten README: the README is the
  setup manual, and a pitch mixed into it would make both worse.
- The proven-breach referee is the centrepiece, framed as a verifiable reward: the lab's
  [[expert-iteration]] loop is the simplest form of training on one.
- No result is claimed: no proven breach yet, the frame runs end to end.

## Open questions / next steps

- Follow-ups planned in separate threads: a fuller trust-ceiling write-up and trade-off stories.

## Connections

- [[ai-security-lab-project]]: the project this overview presents
- [[expert-iteration]]: the training idea the eval story maps to
