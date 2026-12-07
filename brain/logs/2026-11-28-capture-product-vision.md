---
title: 2026-11-28 capture product vision
type: log
tags: [note, ai, security]
date: 2026-11-28
created: 2026-11-28
updated: 2026-11-28
status: seed
---

# 2026-11-28 capture product vision

## Goal

Write down the end product I described, as one "what we're building toward" page, so every
piece of work can be traced back to it.

## What was done

- Wrote [[product-vision]]: the visual agent lab, its eight capabilities, the "you compose the
  agent" idea (model + tools + data + target + instructions), and the general-purpose framing
- Mapped each capability to what the repo does today and to its milestone on [[roadmap]],
  marked near term, mid term or long horizon
- Linked it as the north star from [[roadmap]] (top, Desired end state, M7), the hub
  [[ai-security-lab-project]], [[index]] and [[ai-security-lab]]

## Decisions (and why)

- **The product vision is the north star; the roadmap is the route.** The vision says what and
  why, the roadmap says in what order. One source of truth each, linked both ways
- **General-purpose, security first.** Security gives the lab substance (checkable wins, ready
  practice targets). Security-specific parts go in plug-in places (tools, datasets,
  win-checkers, targets) so a later vertical can reuse the core
- **Training (5) and weight tuning (6) come last.** They're the heaviest and need a trusted
  score first, which matches the agent-first route. The training strategy is unchanged
- **"Changing the weights" means adapters, checkpoints, merges and training knobs**, not editing
  single numbers, which does nothing visible

## Open questions / next steps

- Next real step is still M3 on the HOME PC (see [[roadmap]])
- Decide a simple format for custom tools (capability 4) that can't bypass the scope guard
- Pick a second vertical later, to prove the lab is general-purpose

## Connections

- [[product-vision]]: the page this session wrote
- [[roadmap]]: now links to the vision as its north star
- [[ai-security-lab-project]]: the decision is recorded there
