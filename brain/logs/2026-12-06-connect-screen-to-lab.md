---
title: 2026-12-06 connect the screen to the lab
type: log
tags: [note, software-engineering, security]
date: 2026-12-06
created: 2026-12-06
updated: 2026-12-06
status: seed
---

# 2026-12-06 connect the screen to the lab

## Goal

While the next design picks wait for tomorrow's fetches, make the screen useful for real: Start on
the Run window starts a real agent run, the approval card answers the agent's real questions,
Stop kills the run, and Report shows the real result. Without opening any new way out of the
sandbox.

## What was done

- **UI bridge** (`agent/ui_bridge.py`): a small program that runs inside the toolbox container,
  next to the agent. Start it with `docker compose exec toolbox python -m agent.ui_bridge`. When
  the screen asks for a run, it starts the same `python -m agent` the command line uses, with a
  loadout made of the tools equipped on the Character and the model picked there. When the agent
  stops to ask "Allow this action?", the bridge shows the question on the screen and types back the
  answer. Stop kills the run.
- **A mailbox instead of a network port.** The screen and the bridge never talk over the network:
  they leave small files for each other in `runs/ui/`, a folder the container shares with the
  computer. Like passing notes through a letterbox in a sealed door: the door itself stays shut.
- **The screen's side** is a few lines in `ui/vite.config.ts`: the dev server that `npm run dev`
  starts reads and writes those files, and passes back the run's audit events and its report.
  `ui/src/lab.ts` checks every second whether the bridge is alive. If it is, the top bar says
  "Sandbox online" and the sample badge disappears; if not (or in the online preview), the screen
  plays the scripted sample run as before.
- Tested end to end with a stand-in agent (the real model needs the HOME PC): Start, the approval
  card, Allow, and a "Breach proven" report all came through. Five new tests cover approvals, the
  stop button, the tool filter and the model name.

## Decisions (and why)

- **Files, not a port.** The toolbox sits on the internet-less `lab` network on purpose. Opening a
  port for the screen would be a new door; files through the shared folder need none.
- **The bridge only lets known built-in tools through**, and the model name can't be turned into a
  command-line flag. MCP tools stay command-line only, since each needs its own server.
- **The dev server refuses button presses from other websites** (a foreign `Origin`, or anything
  that isn't JSON), so a page open in another tab can't start a run.
- **A real run can't pause**, only stop: the agent has no pause, so the screen hides that button.
- The scope fence and the "in scope" check now come from the real `scope.yaml` when the bridge runs.

## Open questions / next steps

- First real run from the screen on the HOME PC.
- Tomorrow: the Circular Navigation Bar for the menu, then the next picks.
- History window: list past runs from `runs/`, now that the screen can read them.

## Connections

- [[2026-12-06-spotlight-window-frames]]: the same day's look work on the windows
- [[ai-security-lab-architecture]]: where the bridge sits between the screen and the agent
