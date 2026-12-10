---
title: Trade-offs
type: map
tags: [note, security, software-engineering]
aliases: [tradeoffs, design trade-offs]
created: 2026-12-10
updated: 2026-12-10
status: growing
---

# Trade-offs

Five tensions weighed while building the [[ai-security-lab-project|AI security lab]], and the
decision taken on each. How the parts named here fit together is on
[[ai-security-lab-architecture]].

## 1. Trustworthy result vs. free and local

- **Tension:** the original constraint was a free, open-weight model trained on my own
  hardware. The hardware (AMD RX 5700 with no CUDA, about 8 GB of RAM for Docker) meant a
  locally run model couldn't find much.
- **Decision:** pivot to a capable hosted model (Claude API) for a result I can trust. It is
  paid. The free local path stays alive as a proof of concept, so anyone with better hardware
  can use it.

## 2. Prove the pipeline vs. build a great model

- **Tension:** chase a strong agent first, or prove the software works first.
- **Decision:** PoC first. Prove the whole loop end to end (breach run, collect proven runs,
  CPU-train a LoRA adapter, save and export, load it back) rather than chase a strong agent.
  A great model was explicitly not the PoC's goal: correctness of the system first,
  capability later. The loop itself is [[expert-iteration]].

## 3. Proven breach vs. flagged finding

- **Tension:** count every finding, or only what is provably true.
- **Decision:** a run counts only when a breach is provably true: a challenge flips to solved
  on the target's own scoreboard, or a planted secret marker comes back through the app.
  Flagging a weak header or making a claim counts for nothing. This trades a higher apparent
  hit rate for an honest, objective eval.

## 4. Model-agnostic config swap vs. a rebuild

- **Tension:** build for one model now, or design so any model plugs in.
- **Decision:** the engine takes any model through config (`backend: openai` plus
  `base_url`). Swapping a weak local model for a capable hosted one is a config change and a
  button in the model picker, not a rewrite. More design up front, far cheaper to change
  course later.

## 5. Fenced access vs. blind trust

- **Tension:** convenience of trusting a tool vs. safety of checking everything it does.
- **Decision:** proof code runs in a locked "prover" container that can only reach a
  gatekeeper proxy, which checks every request against `scope.yaml`. Future unattended MCP
  servers get fenced into that same locked network rather than a blind `trusted: true`.
  Safety and verifiability over convenience, in the spirit of [[defense-in-depth]].
