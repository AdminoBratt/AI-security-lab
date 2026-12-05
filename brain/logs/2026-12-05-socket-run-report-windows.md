---
title: 2026-12-05 Socket, Run and Report windows
type: log
tags: [note, software-engineering, security]
date: 2026-12-05
created: 2026-12-05
updated: 2026-12-05
status: seed
---

# 2026-12-05 Socket, Run and Report windows

## Goal

Keep building the interface after [[2026-12-05-first-hud-interface]]: the Socket, Run and Report
windows, with the drop-in orb I saved on 21st.dev interacting with the agent orb.

## What was done

- **Socket (S):** Juice Shop and DVWA as drop-ins, each with its win check; plug one in and the
  top bar and arena follow. I can add my own project with a name, target and win check, but only
  after typing "I own this", and its win check stays editable. The scope fence from `scope.yaml`
  shows read-only.
- **Arena:** a plugged drop-in appears as a second orb beside the agent, joined by a beam; during a
  run the beam brightens and the agent orb leans toward it.
- **Run (R):** Start, Pause/Resume and a red Stop. A scripted sample run against Juice Shop stops
  before `sqli_test` (scope.yaml says sqli asks first) and shows a card with what, why and the risk:
  Allow once or Deny.
- **Report (P):** opens when a run ends. Allowed: "Breach proven", the scoreboard proof, the steps
  and the fix. Denied: "No breach proven", with the SQL error only in "flagged only (does not
  count)". A button reruns to check a fix.
- The R3F Blob I saved in the `AI-LAB` list couldn't be fetched (2 fetches a day, used up). A teal
  Gradient Orb stands in; the pending fetch is noted in `docs/DESIGN_PIPELINE.md`.

## Decisions (and why)

- A drop-in whose target isn't in `scope.yaml` can be plugged in but not run: the screen says to
  add it with `scripts/add_target.py`. The screen never widens the fence.
- DVWA can be plugged in but not run until it has a win check, because a run without a referee
  can't be judged.

## Open questions / next steps

- Next thread: fetch R3F Blob and swap it in. Then wire Run to `agent/` for real runs.

## Connections

- [[ai-security-lab-architecture]]: the screen shows the scope fence, never widens it
- [[product-vision]]: the Socket, Run and Report windows described there
