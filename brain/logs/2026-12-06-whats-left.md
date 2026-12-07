---
title: 2026-12-06 what's left until the end product
type: log
tags: [note, software-engineering, ai]
date: 2026-12-06
created: 2026-12-06
updated: 2026-12-06
status: seed
---

# 2026-12-06 what's left until the end product

## Goal

Wrap up the 2026-12-06 interface session and write down, in one place, what still stands between
today and the end product in [[product-vision]], split into backend and frontend.

## What was done today

- The screen runs the real agent through the UI bridge ([[2026-12-06-connect-screen-to-lab]]).
- History, Transcript ([[2026-12-06-history-window]]) and Train ([[2026-12-06-train-window]]) windows.
- Spotlight window frames from my `AI-LAB` picks ([[2026-12-06-spotlight-window-frames]]).
- A timing bug in the bridge, caught by CI, fixed before the first live use.
- Not yet: any run with a real model from the screen.

## Where things stand (as of 2026-12-06)

The HOME PC is set up and verified (2026-12-03, recorded in project memory rather than a log): all
containers build and run, the isolation check is green, and the M6 tools worked end to end. With
`qwen3:0.6b` neither the baseline nor the tool run proved a breach; the small model is the
bottleneck. `qwen3:8b` ran out of memory, because Docker's WSL2 VM gets about 8 GB of the PC's 16 GB;
`qwen3:4b` fits. Two files from that session are still only on the HOME PC: `eval/history.csv` and
`loadouts/baseline-none.yaml`.

## What's left: backend

1. **First proven breach** (M3/M6): `qwen3:4b` on Juice Shop with the web-breach bag, from the
   screen or the command line; or raise the WSL2 memory cap to run `qwen3:8b`. Commit the two
   leftover files.
2. **Smarter agent** (M6, second half): a recon, hypothesise, exploit, verify routine and playbooks,
   if the stronger model still flounders. First step done 2026-12-07: a model that quits early is sent
   back to work ([[2026-12-07-keep-going]]).
3. **Many runs, then train** (M8 with M5): collect proven runs, build the dataset, fine-tune, load
   the new model in Ollama, and compare it with the baseline. First choose a training route,
   because Unsloth needs NVIDIA and the HOME PC has an AMD RX 5700.
4. **More drop-ins** (capability 7): DVWA, WebGoat and crAPI with their own win checks, then one of
   my own projects as the pilot. Best done as a drop-in format: environment, scope and win check in one place.
5. **Custom tool format** (capability 4): a new tool as a small file that still passes the scope guard. Done 2026-12-07 ([[2026-12-07-forge-own-tools]]).
6. **Unattended runs and scheduling**: MCP tools fenced like the prover instead of asking every call;
   scheduled runs.
7. **Fix loop** (M6): turn a proven breach into a suggested fix and rerun to confirm it.
8. **Weights, visualized** (capability 6): after training works; the longest horizon.

## What's left: frontend

1. **Look**: the four waiting picks, one or two fetches a day: Circular Navigation Bar (menu,
   2026-12-07), Dark Grid (Bag), Tooltip (slots and items), Induction Button (Start/Stop).
2. **Metrics window**: benchmark scores over time from `eval/history.csv`.
3. **Instructions box** (capability 8): type the task instead of the fixed one, probably the Comms window.
4. **Make the screen's edits real**: the Bag writes loadout files (done 2026-12-07, [[2026-12-07-saved-bags]]), the Character lists the models
   actually downloaded in Ollama (done 2026-12-07, [[2026-12-07-real-model-list]]), and adding my own project in the Socket calls
   `scripts/add_target.py`, still behind "I own this". Done 2026-12-07 for projects already running at
   an address ([[2026-12-07-socket-scope-command]]).
5. **Forge window**: once the backend has the custom tool format. Done 2026-12-07.
6. **Live sandbox picture** (capability 2): show what may talk to what inside the arena. Done 2026-12-07
   as the Sandbox window ([[2026-12-07-sandbox-window]]).
7. **Scheduling and a weights view**: last, after the backend parts exist.

## Decisions (and why)

- Order: backend item 1 first, since everything after it (training, comparison, the History
  bars) needs real proven runs; frontend work continues in the cloud in parallel.

## Connections

- [[roadmap]]: the milestone table this list feeds
- [[product-vision]]: the eight capabilities the list is measured against
