---
title: 2026-12-07 cpu setup guide
type: log
tags: [note, ai, security]
date: 2026-12-07
created: 2026-12-07
updated: 2026-12-07
status: seed
---

# 2026-12-07 cpu setup guide

## Goal

Make the home PC setup guide match the real machine: an AMD RX 5700 that the lab doesn't use, so
everything runs on the CPU.

## What was done

- `docs/HOME_PC_SETUP.md`: removed the NVIDIA driver, NVIDIA Container Toolkit and `nvidia-smi`
  steps; the sandbox starts with the plain `docker compose up -d --build`.
- Added a memory note: Docker's WSL2 share is about 8 GB, so `qwen3:4b` fits and `qwen3:8b`
  crashed; raising the `.wslconfig` cap is optional.
- Model examples now use `qwen3:4b`; training and loading point to the CPU trainer
  (`train_cpu.py`, `poc-v1`), with the NVIDIA/cloud-GPU route marked optional, for later.

## Decisions (and why)

- No ROCm instructions: the RX 5700 isn't supported, so they would only be a dead end.

## Open questions / next steps

- The roadmap's old "Next step" paragraph still shows the GPU compose command; fix it once the
  HOME PC rename has merged, to avoid editing the same line twice.

## Connections

- [[2026-12-07-cpu-training]]: the CPU trainer this guide now points to
- [[roadmap]]: the home PC checklist uses this guide
