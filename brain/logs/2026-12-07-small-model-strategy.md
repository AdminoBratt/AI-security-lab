---
title: 2026-12-07 small model strategy
type: log
tags: [note, ai, security]
date: 2026-12-07
created: 2026-12-07
updated: 2026-12-07
status: seed
---

# 2026-12-07 small model strategy

## Goal

Decide how to get from "the lab is built" to "the model is good at breaking in" on my own hardware,
now that the HOME PC turned out to have an AMD card. A strategy talk, no code; the CPU trainer it led
to was built separately ([[2026-12-07-cpu-training]]).

## What was done

- Talked through the order of work for training: small model first, proof of concept first.
- Checked what the AMD RX 5700 really blocks: only the fast NVIDIA trainer, not training itself.
- Looked at colibri (github.com/JustVugg/colibri) as a way to run a much bigger model on my card,
  and shelved it.
- Named a new capability I want later: save a trained model and reuse it elsewhere.

## Decisions (and why)

- **Find the small model's ceiling first.** Train a small model to be as good as possible at one
  thing, breaching systems. Only once we know how good it can get do we pick the next lever: a
  bigger model, a different model, more training and data, or changing the weights more deeply.
  Like tuning a go-kart before buying a race car: you learn what the driver and the track need
  before spending on a bigger engine.
- **Proof of concept first, and it's about the software, not the model.** The first goal is to show
  the whole chain runs correctly on ordinary hardware: a breach run, collect the proven runs, train
  a LoRA adapter (a small add-on file of learned changes) on the CPU with a tiny model and dataset,
  save or export it, load it back and run it. A good model is not the goal of the PoC. Once the chain
  works, anyone with better hardware, or me on a rented cloud GPU, can run it for real.
- **I can train on my own hardware.** The old trainer (`train_qlora.py`, Unsloth) needs an NVIDIA
  card, and the AMD RX 5700 isn't supported by AMD's own GPU toolkit (ROCm), so the card can't speed
  training up. But a small model trains fine on the CPU, just slowly; `train_cpu.py` does that
  ([[2026-12-07-cpu-training]]). Renting a cloud GPU for a few hours is the fallback only if the
  CPU is too slow to try things out. Free and local stays the plan ([[working-preferences]]).
- **colibri is shelved.** It's an open-source engine that runs mixture-of-experts models (big models
  made of many small expert parts) by loading only the experts it needs from disk, and it runs on
  any GPU through Vulkan, my AMD card included. It speaks the same API as OpenAI and Anthropic, so
  it could replace or sit next to Ollama. Not now: the small model comes first. Revisit only if the
  trained small model proves too weak.
- **Save and export a trained model: wanted, not built.** The portable unit is the LoRA adapter
  (tiny), or the adapter merged into the base model and turned into one GGUF file (the single-file
  format Ollama runs anywhere). The clean version is a "Save this model" button on the Character
  sheet that merges, exports and registers it in Ollama, so it shows up in the model list. It rides
  on the training proof of concept; on [[roadmap]] under M5.

## Open questions / next steps

- colibri, if it comes back: how many tokens per second a big model streamed from disk really gives
  over a multi-step run; add it next to Ollama or replace Ollama; its benchmarks are its own and
  unchecked, so one real test on my hardware first.
- How slow CPU training is for `Qwen/Qwen3-0.6B` and a handful of rows (HOME PC checklist step 6),
  and whether Ollama takes the merged folder or needs a GGUF conversion first (step 7).

## Connections

- [[expert-iteration]]: the loop whose training step the PoC proves
- [[2026-12-07-cpu-training]]: the trainer this strategy needed, built the same day
- [[roadmap]]: the strategy section, M5 and the HOME PC checklist
