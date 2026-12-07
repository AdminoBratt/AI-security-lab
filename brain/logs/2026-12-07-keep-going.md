---
title: 2026-12-07 keep going
type: log
tags: [note, ai, security]
date: 2026-12-07
created: 2026-12-07
updated: 2026-12-07
status: seed
---

# 2026-12-07 keep going

## Goal

Give the first real breach run on the HOME PC a better chance. On 2026-12-03 `qwen3:0.6b` quit after
two steps with 38 steps left. Backend item 2 of [[2026-12-06-whats-left]]: a smarter agent.

## What was done

- When the model stops (answers without calling a tool) and the Juice Shop scoreboard shows nothing
  newly solved, the agent sends it back with a short note: no breach proven yet, this many steps
  left, try the most promising lead not tried yet, then check whether it worked. At most 3 times;
  once a breach is proven, a stop is accepted at once.
- The Transcript window shows each time as "Sent back to work".
- Tests: a model that always gives up is sent back exactly as often as allowed, and not at all
  once a breach is proven.

## Decisions (and why)

- **Nudge, not a fixed routine, first.** Like a coach calling "you've got time, try again" rather
  than drawing every play: the smallest change aimed at the one failure seen so far. A full recon,
  exploit and verify routine waits until the HOME PC run shows whether `qwen3:4b` still flounders.
- **Proof decides, not the model.** Whether to send it back depends on the scoreboard, never on the
  model saying it's done ([[working-preferences]]: breach focus).

## Open questions / next steps

- Watch the first `qwen3:4b` run: does it use the extra chances, or repeat itself?

## Connections

- [[ai-security-lab-architecture]]: the run flow now includes the nudge
