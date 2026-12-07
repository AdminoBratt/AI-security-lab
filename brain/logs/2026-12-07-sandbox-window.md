---
title: 2026-12-07 sandbox window
type: log
tags: [note, security, ai]
date: 2026-12-07
created: 2026-12-07
updated: 2026-12-07
status: seed
---

# 2026-12-07 sandbox window

## Goal

Capability 2 of [[product-vision]]: see the sandbox, meaning what's inside it and what may talk to
what (frontend item 6 of [[2026-12-06-whats-left]]).

## What was done

- **Sandbox window (X)**: one box per network, with its containers as tags (agent, model, scope
  proxy, proof scripts, in scope). Sealed networks have no way to the internet; the two that open
  outside (model downloads, opening targets in my browser) have a dashed border and say why.
- It reads `docker-compose.yml` and every `targets/*.compose.yml`, so a project added with
  `scripts/add_target.py` appears on `lab` without any extra step. The preview shows today's layout.

## Decisions (and why)

- **A window, not drawn in the arena.** Like a building's fire-exit map on the wall: it's checked
  now and then, not needed every second, and the arena stays for the agent and its drop-in.
- **From the compose files, not live containers.** The toolbox has no access to Docker, on purpose
  (it would be a way out of the sandbox), so the picture shows the plan, not whether each container
  is running. The isolation check (`scripts/check_isolation.py`) is still what proves the walls hold.

## Open questions / next steps

- Live running/stopped state would need a reader outside the sandbox; not needed yet.
- Next: tomorrow's picks (Tooltip, Induction Button).

## Connections

- [[ai-security-lab-architecture]]: the networks this window draws
