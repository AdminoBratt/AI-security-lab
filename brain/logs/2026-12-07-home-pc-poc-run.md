---
title: 2026-12-07 home PC PoC run
type: log
tags: [note, ai, security]
date: 2026-12-07
created: 2026-12-07
updated: 2026-12-07
status: seed
---

# 2026-12-07 home PC PoC run

## Goal

Get the HOME PC up to date, then run the proof of concept end to end on its CPU: breach attempt,
proven-runs dataset, LoRA training, save, load back. The point is to prove the software, not the
model ([[2026-12-07-small-model-strategy]]).

## What was done

- **Up to date:** `main` was already even with GitHub at the PR #46 merge. `brain/templates/log.md`
  shows as changed only because of Windows line endings; left alone.
- **Sandbox:** `docker compose up -d --build` (plain CPU compose). DVWA's web server didn't come
  back after the unclean shutdown on 2026-12-03 (stale Apache pid file), so its container was
  recreated. Then `check_isolation.py`: 12 of 12 OK.
- **Breach run:** `qwen3:4b`, web-breach bag, `--auto-approve`, Juice Shop scoreboard at 0 solved.
  10 model steps in about 45 minutes (1 to 10 minutes a step on the CPU), all 3 "keep going"
  nudges used ([[2026-12-07-keep-going]]), only browsing and GET requests. Result: **0 proven
  breaches, 0 findings.** The proof gate worked: scoreboard readable, nothing newly solved, nothing
  counted. Run `20261207-202948-e3b9d0`.
- **Dataset:** `prepare_dataset.py --runs runs --tasks training/examples/seed_tasks.jsonl` skipped
  all 6 runs on disk (none proved a breach) and wrote the 4 seed tasks: 3 train, 1 test.
- **Training:** `train_cpu.py --base Qwen/Qwen3-0.6B --merge` in a `.venv` (torch 2.15 CPU,
  transformers 5.27, peft 0.22): **49 seconds**, loss 4.73, 3.42, 2.84, test loss 3.99. Adapter 31 MB,
  merged model 2.3 GB (full precision) in `training/outputs/poc-v1`.
- **Load back:** the adapter loads on top of the base model with peft and answers a security
  question, so the saved file is valid.
- **Into Ollama:** `ollama create` from the merged folder (route A in `training/Modelfile.example`)
  fails on the pinned `ollama/ollama:0.6.8`: `unsupported architecture "Qwen3ForCausalLM"`.
  Downloading llama.cpp for the GGUF conversion was stopped by Claude's auto-mode safety check;
  the session ended before Admino gave the OK.

## Decisions (and why)

- Used the seed tasks for training because no run proved a breach. Roadmap item 6 allows that, and
  the goal is to prove the pipeline, not the model.
- Ran with `--auto-approve`: Juice Shop is a throwaway practice target and the scope guard still
  allows only Juice Shop and DVWA. Saves sitting at the keyboard during a 45-minute run.

## Open questions / next steps

- Get the trained model into Ollama: either the GGUF conversion with llama.cpp's
  `convert_hf_to_gguf.py` (route A's fallback, needs Admino's OK for the download) or a PR that
  raises the Ollama version pin if a newer Ollama imports Qwen3 safetensors (not checked yet).
  Then pick `poc-v1` and run it once.
- `qwen3:4b` doesn't get near a breach by itself: it maps pages and stops. Ideas for later: a more
  focused task text, or a playbook step (recon, hypothesise, exploit, verify).
- Gotcha: in Git Bash, set `MSYS_NO_PATHCONV=1` before `docker compose exec ... /models/...`, or
  Git Bash rewrites `/models` to `C:/Program Files/Git/models`.

## Connections

- [[2026-12-07-cpu-training]]: the trainer this run used; answers its open question about Ollama
- [[2026-12-07-small-model-strategy]]: why the PoC proves the software, not the model
- [[roadmap]]: the HOME PC checklist this session worked through
