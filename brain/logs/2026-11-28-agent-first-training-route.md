---
title: 2026-11-28 agent-first training route
type: log
tags: [note, ai, security]
date: 2026-11-28
created: 2026-11-28
updated: 2026-11-28
status: evergreen
---

# 2026-11-28 agent-first training route

## Goal

Lock the agreed training strategy into the brain, so every later session follows the same
route instead of drifting back to "find a dataset and train on it".

## What was done

- Deleted the old roadmap artifact that lived outside the repo, so [[roadmap]] is the only
  roadmap left (one source of truth).
- Added a **Strategy** section to [[roadmap]]: the route in priority order, the improvement
  levers ranked cheapest first, and the work order mapped onto the milestones.
- Re-framed the milestones without renumbering them: M6's tools half is pulled forward to
  right after the M3 baseline, M8 is now the core engine instead of an optional extra, M5 runs
  inside the M8 loop, and M4 public datasets are optional warm-up. Updated the Status table.
- Wrote [[expert-iteration]] as an idea page and linked it from the roadmap, [[data-sources]],
  the security map and [[ai-security-lab]].
- Updated the hub [[ai-security-lab-project]] with the decision and two new open questions,
  and re-ordered "Order of work" on [[data-sources]].

## Decisions (and why)

- **Agent first, training second.** The open-weight base model already knows a lot about
  security; what it lacks is hands. Real tools (shell, browser, proxy, sqlmap, a proof sandbox)
  in the sandbox are the biggest early win and need no training.
- **Training data is the output of the loop, not an input.** Run the agent, log every attempt,
  keep only runs the breach-only win-checker confirms, fine-tune on those, repeat. A better
  model makes better transcripts. Ready datasets are optional warm-up or reference.
- **Lever order: tools, scaffolding, retrieval and playbooks first; expert iteration as the
  core; reinforcement learning last.** The first group is cheap with big gains. RL waits until
  the win-checker can't be fooled, or the model learns to fake wins.
- **Keep the milestone numbers.** Code and docs refer to M3, M5 and so on, so the roadmap gives
  a work order instead of renumbering.
- **Why the M3 baseline still comes first:** it measures the raw model plus today's tools, so
  the tools step and every training round have to beat a real number.

## Open questions / next steps

- **Next, on the HOME PC:** the M3 baseline (unchanged; steps in `docs/HOME_PC_SETUP.md`).
- Then the M6 tools half: decide which tools to add first and how each stays inside the scope
  guard.
- Design a win-checker that can't be fooled, starting with the Juice Shop scoreboard.

## Connections

- [[roadmap]]: where the strategy now lives
- [[ai-security-lab-project]]: the decision is recorded there
- [[expert-iteration]]: the idea at the centre of the route
