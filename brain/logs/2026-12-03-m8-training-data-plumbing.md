---
title: 2026-12-03 M8 training-data plumbing
type: log
tags: [note, ai, security]
date: 2026-12-03
created: 2026-12-03
updated: 2026-12-03
status: seed
---

# 2026-12-03 M8 training-data plumbing

## Goal

Build the part of the [[expert-iteration]] loop (roadmap M8) that turns runs into training data:
save each run in a reusable form, keep only runs that proved a breach, and package them in a
format open-weight fine-tuning tools accept. Cloud only: no model, Docker or live attack.

## What was done

- Each run now also saves `runs/<run-id>/tools.json`, the list of tools the model was shown.
  The transcript (`transcript.json`) and the scoreboard proof (the `proof` line in
  `audit.jsonl`) were already saved, so no new format was invented.
- `training/prepare_dataset.py` now picks runs by their proof: a run counts only when its
  `proof` event lists at least one newly solved challenge. A run where the scoreboard couldn't
  be read, that crashed before the proof, or where the model only *flagged* findings is
  dropped. The hand-made `GOOD` marker is gone.
- Kept runs are written as `{"messages": [...], "tools": [...]}` lines, the Hugging Face chat
  format with tool calls. Tool-call arguments are turned into objects, and secrets are scrubbed
  from them too (a proof script can contain a password). Checked by rendering a row with the
  real Qwen3, Qwen2.5 and Llama 3.1 chat templates.
- `training/train_qlora.py` reads those rows and passes the tool list to the model's own chat
  template. It still runs only on the HOME PC.
- 3 new tests; 77 pass.

## Decisions (and why)

- **The proof picks the data, not a person.** Breach focus ([[working-preferences]]): only a
  scoreboard-proven breach counts, and a filter in code can't be talked into a near-miss.
- **Hugging Face chat format with tools.** Unsloth, TRL and Axolotl all read it, and each model's
  own template turns it into that model's tool-call style, so swapping the base model needs no
  rework.
- **`run_python`'s guard is not fixed in this change.** Checking it showed the known limit is
  bigger than logged in [[2026-12-03-agent-tool-layer]]: not only `ctypes`, but a one-line call
  to Python's low-level `_socket` module connects to an out-of-scope address. Patching more
  Python holes is whack-a-mole, like locking windows one by one while the wall is paper. The
  real fix is at the network level ([[defense-in-depth]]), which is its own piece of work.

## Open questions / next steps

- **Before the loop runs unattended:** give `run_python` a network-level lock, for example run
  each script in its own network namespace (a private, empty network) whose only way out is the
  scope-checked HTTP tool, or in a container joined only to in-scope targets. Until then, keep
  the operator's yes on every script, which means no `--auto-approve` for M8 runs.
- On the HOME PC: run the agent many times on Juice Shop, build the dataset, fine-tune, score.
- A run keeps its whole transcript, including steps after the breach. Trim to the winning steps
  only if training shows the extra steps hurt.

## Connections

- [[expert-iteration]]: this is the filter step of that loop
- [[roadmap]]: M8 status
- [[ai-security-lab-architecture]]: audit log and training rows updated
