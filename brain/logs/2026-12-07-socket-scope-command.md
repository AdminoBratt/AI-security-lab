---
title: 2026-12-07 socket adds my project to scope
type: log
tags: [note, security, ai]
date: 2026-12-07
created: 2026-12-07
updated: 2026-12-07
status: seed
---

# 2026-12-07 socket adds my project to scope

## Goal

Make "add my own project" in the Socket real (frontend item 4 of [[2026-12-06-whats-left]]): I want
to do it from the screen, with no commands.

## What was done

- A project I add in the Socket (after typing "I own this") that isn't in scope yet gets an
  **Add to scope** button. The screen leaves a note for the UI bridge, which runs
  `scripts/add_target.py <name> --url http://<host:port> --i-own-this`, the same script as the
  command line, then sends the new scope back. The drop-in stops saying "not in scope" at once.
- The script's own checks still apply: a public internet address is refused, and the screen shows
  why ("public IPs are blocked").
- A project that must be built from a Dockerfile still needs the command and a sandbox restart:
  the toolbox can't start containers, on purpose.
- Tested end to end with the real bridge: a LAN address is added, a public one refused.

## Decisions (and why)

- **The screen may widen the fence for my own running project.** My choice on 2026-12-07; it
  replaces the 2026-12-05 rule that the screen couldn't. At first I picked "show the command",
  then chose no commands. It stays safe like a hotel key card: the front desk (the add_target
  script) still checks every new door, and only after I say "I own this"; the scope guard still
  checks every step of a run ([[ai-security-lab-architecture]], boundaries).
- **Only through the bridge, never the web server.** The bridge runs inside the sandbox and only
  while I start it, and the dev server refuses requests from other websites.

## Open questions / next steps

- Next: the Bag saving loadout files.

## Connections

- [[2026-12-07-forge-own-tools]]: the same day's other screen work
