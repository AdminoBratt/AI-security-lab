---
title: 2026-12-07 socket scope command
type: log
tags: [note, security, ai]
date: 2026-12-07
created: 2026-12-07
updated: 2026-12-07
status: seed
---

# 2026-12-07 socket scope command

## Goal

Make "add my own project" in the Socket lead somewhere real (frontend item 4 of
[[2026-12-06-whats-left]]), without letting the screen widen what the agent may attack.

## What was done

- A project I add in the Socket that isn't in scope yet now shows the exact command to run in the
  lab folder, e.g. `python scripts/add_target.py my-shop --url http://192.168.1.50:8080`, plus the
  `--build` form for a project with a Dockerfile. The script asks "I own this" again when I run it.

## Decisions (and why)

- **The Socket shows the command; it doesn't run it.** My choice on 2026-12-07. Like a bank that
  fills in the form but still wants my signature: changing what the agent may attack stays a
  deliberate step I take, which keeps the 2026-12-05 rule that the screen can't widen the fence
  ([[ai-security-lab-architecture]], boundaries).

## Open questions / next steps

- Next: the Bag saving loadout files.

## Connections

- [[2026-12-07-forge-own-tools]]: the same day's other screen work
