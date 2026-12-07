---
title: 2026-12-07 cpu training
type: log
tags: [note, ai, security]
date: 2026-12-07
created: 2026-12-07
updated: 2026-12-07
status: seed
---

# 2026-12-07 cpu training

## Goal

Make fine-tuning possible on my own hardware for a proof of concept. The PoC only has to show the
software works end to end (proven runs, dataset, adapter, load it back), not make a good model.
`training/train_qlora.py` uses Unsloth, which needs an NVIDIA card; the HOME PC has an AMD RX 5700.

## What was done

- `training/train_cpu.py`: trains a LoRA adapter on the CPU with plain `transformers` + `peft`. It
  reads the same `training/data/*.jsonl` rows as `train_qlora.py`, renders them with the model's own
  chat template, trains one example at a time, prints the loss, and saves the adapter. `--merge` also
  saves base + adapter as one model folder for Ollama.
- `training/requirements-cpu.txt` for it, and a `cpu-training` CI job that installs CPU-only torch.
- `tests/test_train_cpu.py` really trains: it builds a tiny random Qwen3 model and tokenizer on the
  spot (no download), trains for a few steps, then loads the adapter back and checks that the merged
  model gives the same answers as base + adapter. Takes a few seconds.
- The Train window's step 3 now shows the CPU command, and its "needs an NVIDIA card" warning is
  replaced by a note that CPU training is slow but works anywhere.
- `training/Modelfile.example`, `docs/HOME_PC_SETUP.md` and `docs/HOW_IT_WORKS.md` show both routes.

## Decisions (and why)

- **Keep both trainers.** CPU for the PoC on any PC; `train_qlora.py` stays for real training on a
  rented NVIDIA GPU. A plain training loop instead of a training framework: fewer moving parts, and
  a PoC dataset is small.
- **Export = a merged model folder, not GGUF yet.** Making a GGUF needs llama.cpp's converter, a
  separate tool. Ollama can import a model folder directly for some model types; whether it takes
  Qwen3 couldn't be checked in the cloud, so it's a step on the HOME PC checklist, with the llama.cpp
  converter as the fallback.

## Open questions / next steps

- How slow CPU training really is on the HOME PC for `Qwen/Qwen3-0.6B` and a handful of rows.
- Does `ollama create` take the merged Qwen3 folder? If not, add the GGUF conversion. Answered 2026-12-07: no, Ollama 0.6.8
  refuses it, so the GGUF conversion is needed ([[2026-12-07-home-pc-poc-run]]).
- Later: a "Save this model" button that does the merge and the Ollama import from the screen.

## Connections

- [[expert-iteration]]: this is its training step, now runnable without an NVIDIA card
- [[2026-12-06-train-window]]: the window whose NVIDIA warning this replaces
- [[roadmap]]: M5 status and the HOME PC checklist
