---
title: 2026-12-08 breach referee
type: log
tags: [note, security]
date: 2026-12-08
created: 2026-12-08
updated: 2026-12-08
status: seed
---

# 2026-12-08 breach referee

## Goal

Give my own apps an objective win check. Juice Shop proves a breach with its own scoreboard; my apps
have none, so until now a run against them could never count as a proven breach.

## What was done

- `agent/referee.py`: a referee file lists wins, each with a secret marker I plant in the running app
  where a stranger must never reach. After the run (and before each nudge) it checks the transcript.
- `python -m agent --referee referees/<app>.yaml` uses it instead of the scoreboard; its wins go into
  the same `proof` event, so the report, History, Metrics and the training filter work unchanged.
- The Socket window has a **Secret marker** field and a **Make one** button for my own drop-ins; the
  bridge writes it to `runs/ui/referee.yaml` and checks it. The marker never goes into the task.
- Worked example `referees/example.yaml` (a notes app: another user's note, the admin page, a file
  outside the upload folder) and a test that breaks into a tiny live notes app with the real tool runner.
- `docs/ADD_A_PROJECT.md` explains it in plain words. Report wording now says "the win check", not
  only "the Juice Shop scoreboard".

## Decisions (and why)

- **Secret markers, not a pass/fail script per app.** One shape covers reading other users' data,
  reaching admin pages and reading server files, needs no code from me, and fits a button.
- **Only the first appearance decides.** A marker counts only if it first shows up in what a tool that
  talks to the target got back. If the model typed it first (guessed it, or echoed it back), or it was
  in the task, or came from reading source code or an MCP tool, it proves nothing. The model never
  grades its own homework.
- Referee files hold secrets, so `referees/*.yaml` stay local; only the example is shared.

## Open questions / next steps

- Breaches that change something (a changed password, a deleted row) aren't covered: likely a referee
  request before and after the run, like the scoreboard. Add it when a real target needs it.
- First real run against one of my own apps on the HOME PC.

## Connections

- [[expert-iteration]]: the referee is the checker the loop keeps runs by, now for my own apps too
- [[defense-in-depth]]: the marker check sits outside the model, like the other locks
- [[ai-security-lab-project]]: where this decision is recorded
