---
title: 2026-12-07 home pc rename
type: log
tags: [note, security]
date: 2026-12-07
created: 2026-12-07
updated: 2026-12-07
status: seed
---

# 2026-12-07 home pc rename

## Goal

Rename the machine called "GPU PC" to "HOME PC" everywhere, since its graphics card won't be used.

## What was done

- Replaced "GPU PC" with "HOME PC" across the brain, docs, README, CLAUDE.md and code comments,
  including the roadmap checklist heading ("Next HOME PC session") and older dated logs.
- Renamed `docs/GPU_PC_SETUP.md` to `docs/HOME_PC_SETUP.md` and updated every link to it.

## Decisions (and why)

- **The machine is now the HOME PC.** It has an AMD Radeon RX 5700, which the trainer can't use,
  so heavy work runs on its CPU. Only the name changed: the hardware facts stay as they were.
  "GPU" still appears where it means a graphics card (for example "rent a cloud GPU").

## Open questions / next steps

- None. The HOME PC checklist on [[roadmap]] is still the next real step.

## Connections

- [[ai-security-lab-project]]: the decision is listed there
- [[2026-12-07-cpu-training]]: why the HOME PC trains on its CPU
