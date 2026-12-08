---
title: 2026-12-08 hosted models
type: log
tags: [note, ai, security]
date: 2026-12-08
created: 2026-12-08
updated: 2026-12-08
status: seed
---

# 2026-12-08 hosted models

## Goal

Make a capable hosted model (Claude's API, or any OpenAI-compatible one) a choice on the screen,
not a line in a config file, after the plan moved from training a weak local model to driving the
agent with a capable one. I add the API key later, when it's time to run.

## What was done

- The Character window got **Add a hosted model**: model id, endpoint (https only, prefilled with
  Claude's `https://api.anthropic.com/v1`) and API key. It saves to `hosted_models.json` in the repo
  folder, which git ignores. The model then shows in the Model picker as "hosted", or "add your key"
  while no key is saved; Run won't start with it until the key is there. The screen never gets the
  key back, only whether one is saved.
- A new **model gateway** service (`agent/model_gateway.py`) sits on the `lab` and `egress` networks,
  like the Ollama server. The agent asks it, and it passes chat requests on to the saved endpoint and
  adds the key. The UI bridge points a run at it when the picked model is a hosted one.
- Local Ollama models work exactly as before.
- Tests: a stub stands in for the hosted model and checks that the key is added by the gateway only,
  that a missing key, an unknown model or a plain-http endpoint is refused with a clear message, and
  that the key never appears in the agent's command.

## Decisions (and why)

- **A gateway, not internet for the agent.** The toolbox stays sealed. Like a receptionist who makes
  the one phone call you're allowed: the gateway calls only the numbers I saved, and only it knows
  the key. So a tricked agent can't reach the internet or read the key from its own process.
- **Claude through its OpenAI-compatible endpoint.** The agent's existing `openai` backend already
  speaks that format, so no new client code was needed.
- **Key saved from the screen into a gitignored file**, like `.env`: never in `model.yaml`, never
  logged, and the file is written readable by my user only.

## Open questions / next steps

- Paid: Claude's API costs per use, and the provider sees what the agent sees, so use it only on my
  own apps.
- Not tried against the real API yet (no key in the cloud). First real run: add the key, pick the
  model, start a run on the HOME PC with the full sandbox up (`docker compose up -d --build`).

## Connections

- [[ai-security-lab-architecture]]: the gateway is a new part and a new boundary
- [[roadmap]]: the M7 row
