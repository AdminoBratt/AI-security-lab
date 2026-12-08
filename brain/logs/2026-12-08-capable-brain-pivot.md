---
title: 2026-12-08 capable brain pivot
type: log
tags: [note, security, ai]
date: 2026-12-08
created: 2026-12-08
updated: 2026-12-08
status: seed
---

# 2026-12-08 capable brain pivot

## Goal

Decide the fastest path to a security lab whose verdict I can **trust** on my own apps, then build
what that path needs. Wrap-up of the whole day's session.

## What was done

- **Strategy pivot.** The local train-and-fine-tune path is parked, including the open step from
  [[2026-12-07-home-pc-poc-run]] (converting `poc-v1` to GGUF so Ollama loads it). My hardware can't
  run, train or fine-tune a model strong enough to give an outcome I'd trust. Running everything on
  my own PC stays as a **proof of concept**, so anyone with a better PC can use the lab as it is.
- **What I want instead, for my own use:** a capable model dropped into the sandbox with
  instructions and tools, hunting for holes where a **stranger's input meets my app**: sign-up,
  login, payments, file uploads, admin pages. The lab's engine already does this (agent loop, tools,
  sandbox, scope guard, Socket). Only two things were missing, both built today:
  - a capable **hosted brain**, picked with a button in the Character window
    ([[2026-12-08-hosted-models]], PR 50);
  - a **referee for my own apps**, so a breach counts without a scoreboard: secret markers set
    from the Socket ([[2026-12-08-breach-referee]], PR 51).
- The screen got its last look picks: the Induction Button on Start and Stop
  ([[2026-12-08-induction-button]], PR 48) and windows that unfold from their centre instead of the
  Tooltip pick ([[2026-12-08-window-unfold]], PR 49).
- The quick loop for pointing the agent at my own app, all from the screen, is now in
  [`docs/ADD_A_PROJECT.md`](../../docs/ADD_A_PROJECT.md) ("The quick loop, from the screen"). In short:
  start the sandbox and the screen on the HOME PC, pick the brain (C), put my app in scope (S), make
  and plant a secret marker (S), equip `web-breach` (B), Start (R) and watch (L), read the verdict (P),
  compare runs (H). The old "test one of your own projects" steps in the HOME PC guide pointed at
  hand-editing `scope.yaml`; they now point to that loop.

## Decisions (and why)

- **Capable hosted brain first, local training parked.** It's the shortest path to a result I can
  trust. Like hiring an experienced locksmith to test my locks instead of training an apprentice on a
  slow workbench: the workshop (sandbox, tools, referee) is the same either way.
- **Claude's API is the recommended default brain** (strongest at long, multi-step reasoning). It is
  **paid per use**, billed separately through console.anthropic.com, not part of a Claude Pro plan.
  The build is key-agnostic: any OpenAI-compatible endpoint works. I add my own key when I want to
  run; until then the model shows "add your key" and Run won't start with it.
- **The rig is complete; what's left is horsepower, not software.** Load a target in the Socket, the
  agent attacks in the sandbox, the verdict comes with proof, and History keeps it. To make it find
  real things I need either an API key (fastest, pay per run) or better hardware / a rented cloud GPU.
  The free local model runs today on the HOME PC, but it will find little because it's weak, not
  because my apps are safe.
- **Trust ceiling.** A clean pass means "nothing this agent knew to try got through". That's
  confidence, not a guarantee the app is airtight, and not a replacement for a professional pentest
  before a big launch.

## Open questions / next steps

- First real run against one of my own apps, with my API key, on the HOME PC.
- Breaches that change something (a reset password, a deleted row) aren't caught by secret markers
  yet; next step for the referee.
- If I ever pick the local path back up: GGUF conversion of `poc-v1`, then the small-model ceiling
  ([[2026-12-07-small-model-strategy]]).

## Connections

- [[2026-12-07-small-model-strategy]]: the plan this one parks
- [[ai-security-lab-project]]: where the decision is recorded
- [[roadmap]]: current focus and the parked steps
