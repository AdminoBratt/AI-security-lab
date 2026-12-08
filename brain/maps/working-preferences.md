---
title: How I like to work
type: map
tags: [note, knowledge-management]
aliases: [working preferences, working style, how admino works]
created: 2026-11-27
updated: 2026-12-08
status: growing
---

# How I like to work

My standing preferences for how Claude works with me on this project. `CLAUDE.md` imports this
page, so every session starts with it loaded. When a new lasting preference shows up during
work, Claude adds it here (rule in `CLAUDE.md`). Newest additions go at the end of each section,
with the date they were added.

## Planning

- **Work backward from the outcome.** Start from the finished result, then pick the most
  efficient path to it. Skip steps that don't move toward it. (2026-11-25)

## Cost and tools

- **The free option by default.** Open-weight models, trained and served on my own HOME PC, and
  free open-source tools. No paid APIs or subscriptions unless I ask. I have time; I'd rather
  wait than pay. (2026-11-25)
- **Heavy work runs on the HOME PC.** My daily PC can be weak, and cloud sessions don't run the
  model or training. (2026-11-26)
- **Keep moving on the weak laptop.** Don't wait for the HOME PC: prove things end to end on the
  laptop with a tiny model, built so the bigger model swaps in later with no rework. (2026-11-29)
- **Proof of concept first, then rent if it's worth it.** Prove the software works end to end on my
  own hardware (slow is fine, a small model is fine). Only rent a cloud GPU when I want to train
  seriously. (2026-12-07)
- **Trust beats free for my own apps.** For testing my own apps I'll pay for a capable hosted brain
  (Claude's API) with my own key, added when I'm ready to run; build it key-agnostic and leave the
  key empty until then. The free local setup stays as the proof of concept. (2026-12-08)

## What counts as success

- **Breach focus.** A run counts only when the agent *proves a breach* (reads data it shouldn't,
  logs in as another user, chains flaws into a compromise), not when it flags a weak header or
  a minor code smell. Benchmarks and training reward proven breaches. (2026-11-26)
- **Only my own systems**, always inside the scope file and the sandbox. (2026-11-25)

## How to explain things

- **I'm new to software engineering.** Explain jargon in plain words, with an everyday analogy
  the first time a term comes up (sandbox, CI, VRAM, staging). Don't assume prior knowledge.
  (2026-11-25)

## How the project should run

- **Automatic by default.** If something needs keeping up to date (logs, roadmap, architecture,
  this page), make it update itself as part of the work, not a chore for me. (2026-11-27)
- **One source of truth.** Each thing lives in one place and everything else links to it, so
  nothing goes stale. (2026-11-27)
- **Everything in the repo.** Code, notes and plans live together in `ai-security-lab`, so one
  clone gives a session the full picture. (2026-11-27)
- **Datasets get judged, then filed in one place.** When I share a dataset, evaluate whether
  it's worth training or testing on, and record it as a card in the datasets catalog so the
  data pipeline can use it later. (2026-11-27)
- **Step by step, and Claude runs the commands.** When setting something up on my machine, go
  one step at a time, explain each step briefly, and run the commands for me; hand me a command
  only when Claude is blocked from running it. (2026-11-29)

## How code is written

- **Ponytail on every code change.** Use the ponytail skill: the laziest solution that fully
  works (YAGNI, standard library first, the smallest complete change), and say in the PR
  description that ponytail was applied. (2026-11-30)
- **UI is built with the design pipeline, layout from the mockup, look from my picks.** Interface
  code follows `docs/DESIGN_PIPELINE.md`: 21st.dev picks for the look, Astryx components, hairline
  icons, Hallmark and unslop checks, plus ponytail. `docs/design/agent-lab-hud.html` gives only the
  layout (a WoW-style HUD); never copy its colours, fonts or effects. (2026-12-03, changed 2026-12-05)
- **I pick the look myself.** Show me options (21st.dev components, themes, templates) to choose
  from rather than deciding the visual style for me. (2026-12-05)
- **The screen does it, no commands.** Anything I'd do in the lab (add a project, pick a model,
  start a run) should be a button on the screen, not a command I type, as long as the same safety
  checks run behind it. (2026-12-07)

## Related

- [[ai-security-lab-project]]: the project these preferences apply to
- [[roadmap]]: the plan built from them
