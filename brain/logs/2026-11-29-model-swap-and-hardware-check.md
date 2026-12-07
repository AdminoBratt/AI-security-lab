---
title: 2026-11-29 model swap and hardware check
type: log
tags: [note, ai, security]
date: 2026-11-29
created: 2026-11-29
updated: 2026-11-29
status: seed
---

# 2026-11-29 model swap and hardware check

## Goal

Make capability 1 of [[product-vision]] ("pick an open-weight model") a real feature: one
settings file picks the model, and a hardware check suggests a size that will run. Then get the
sandbox running on my weak laptop (Windows 10, i5-1135G7, 8 GB RAM, Intel Iris Xe, no GPU)
without a target app, so I can prove the loop end to end before the HOME PC.

## What was done

- `model.yaml` at the repo root is now the one place that picks the model: `name`, `backend`
  (`ollama` or `openai`), `base_url`, `context_size`, `temperature`, `timeout`. Read by
  `agent/model_config.py`. Order: command-line flag > `LLM_*` environment variable > file >
  default. Unknown settings and bad backends are refused with a clear message.
- `agent/llm.py` has two backends. `ollama` now uses Ollama's own chat API, because its
  OpenAI-style API ignores the context size; `openai` keeps the OpenAI-compatible API for
  llama.cpp's server or vLLM. Both hand the agent the same reply shape.
- `scripts/check_hardware.py`: plain Python, no installs. Reads RAM, CPU and GPU/VRAM on Windows,
  Linux and macOS, treats built-in graphics as "no GPU", knows that Docker on Windows (WSL2)
  gets half the RAM unless `.wslconfig` says otherwise, lists models that fit, suggests one, and
  `--write` puts it in `model.yaml` without losing the comments. On the CPU it never suggests
  more than `qwen3:4b`, because bigger ones are too slow to be useful.
- `scripts/check_isolation.py` replaces the bash-only check (the `.sh` now calls it), so it runs
  in PowerShell, and skips practice apps that aren't started.
- Docs: `docs/MODEL_SETUP.md` (pick and swap), `docs/LAPTOP_SETUP.md` (sandbox without targets on
  a laptop, PowerShell step by step). README and HOME PC guide point to `model.yaml`.
- Follow-up: `brain/.obsidian/` is now gitignored and untracked, because Obsidian rewrites
  those files on every machine and they kept showing up as changes. The starter settings (graph
  colours, templates folder) moved to `docs/obsidian/`, copied in once per machine.
- Tests: `tests/test_model_config.py` (precedence, validation, both backends, the laptop's
  suggestion, GPU sizes, `.wslconfig`, `--write`).

## Decisions (and why)

- **`model.yaml` sits next to `scope.yaml` at the root**: the two files I edit most, side by
  side; no new folder.
- **The laptop gets `qwen3:1.7b`** (or `qwen3:4b` after giving Docker 5 GB): Docker gets about
  4 GB on an 8 GB Windows machine, minus about 1 GB for the sandbox. Qwen3 is first choice at each
  size because it handles tool calls well.
- **Prove the plumbing on the laptop now, the brain later on the HOME PC.** Swapping is a one-line
  edit, so nothing done on the laptop is thrown away. This doesn't change the route on [[roadmap]].
- **Not done: giving Claude live access to my Docker.** The sandbox's whole point is that nothing
  outside reaches in. Claude can run commands on the laptop through a Remote Control session
  that I approve, which reads the repo (and so the brain) directly.

## Open questions / next steps

- Run `docs/LAPTOP_SETUP.md` on the laptop and confirm the hardware check output matches.
- Then M3 proper on the HOME PC; run the hardware check there to pick the size.

## Connections

- [[product-vision]]: this is capability 1
- [[roadmap]]: M0 can now be proven on the laptop
- [[ai-security-lab-architecture]]: new parts `model.yaml` and the hardware check
