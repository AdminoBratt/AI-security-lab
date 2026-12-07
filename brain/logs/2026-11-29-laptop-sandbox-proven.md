---
title: 2026-11-29 laptop sandbox proven
type: log
tags: [note, security, ai]
date: 2026-11-29
created: 2026-11-29
updated: 2026-11-29
status: seed
---

# 2026-11-29 laptop sandbox proven

## Goal

Run `docs/LAPTOP_SETUP.md` on my weak laptop (Windows 10, i5-1135G7, 8 GB RAM, Intel Iris Xe,
no GPU), one step at a time with Claude running the commands: first the empty sandbox, then a
tiny model, then one agent run end to end. No practice target yet.

## What was done

- PRs #9 (model swap and hardware check, see [[2026-11-29-model-swap-and-hardware-check]]) and
  #10 (stop tracking `brain/.obsidian/`) were merged; the laptop clone pulled them.
- **Empty sandbox:** `.wslconfig` already gave Docker 5 GB (Docker sees 4.8 GiB).
  `docker compose up -d --build toolbox` built and started the toolbox only.
  `python scripts\check_isolation.py`: example.com, 1.1.1.1 and github.com blocked (`OK`), the
  model server and practice apps `SKIP`. A shell in the toolbox works (user `tester`, repo at
  `/workspace/lab`, Python 3.12).
- **Model:** the laptop lagged badly (about 0.5 GB of RAM free with Edge and VS Code open, while
  Docker pulled the 5.2 GB Ollama image), so the model went down to `qwen3:0.6b` (522 MB), the
  smallest Qwen3 that still makes tool calls. It said hello in about 30 seconds. The isolation
  check then showed the model server reachable and the internet still blocked.
- **Whole loop:** run `20261129-215355-83a53a` with `--auto-deny`, about 35 seconds. The audit
  log shows the scope guard **refused** `example.com` ("not in scope") and `juice-shop` failed to
  connect because it isn't started. Exactly the expected result: both locks work.

## Decisions (and why)

- **`qwen3:0.6b` stays laptop-only.** `model.yaml` on the laptop says `qwen3:0.6b`, but that
  change is not committed: it's a proof-of-plumbing setting for an 8 GB machine, and each computer
  picks its own size with `scripts/check_hardware.py`. The repo keeps `qwen3:1.7b`.
- **Trust the audit log, not the model's summary.** The tiny model's summary claimed the
  example.com request "was successful". The plumbing is proven; the brain is not, and that's
  fine for now (see [[defense-in-depth]]: the locks don't depend on the model being right).
- **Deleted an old Windows port-forwarding rule** (`netsh interface portproxy`, 0.0.0.0:11434 to
  127.0.0.1:11434), left over from an earlier Ollama setup. It blocked the lab's Ollama port and
  also exposed that port to the whole Wi-Fi network.

## Open questions / next steps

- **Bug:** the model's `<think>` notes leak into the report's summary. Strip them in the agent
  before writing the report.
- **Bug-ish:** a small model can misreport what happened. Later, the report could list what the
  audit log says happened (refused, errored, succeeded) next to the model's own summary.
- Next on the laptop: start Juice Shop (`docker compose up -d juice-shop`, about 300 MB) and run
  the agent against it once, to watch it reach a real target.
- Then M3 proper on the HOME PC.
- Laptop gotchas, for the next session: Claude's PowerShell tool fails there (it wants .NET 9,
  only .NET 8 is installed), so Claude uses Git Bash; Claude's safety filter blocked it from
  starting the Ollama container, so I ran that command myself; close Edge and VS Code before
  starting the model.

## Connections

- [[roadmap]]: M0 is now proven on the laptop
- [[defense-in-depth]]: the first real run where the scope guard refused an out-of-scope target
- [[2026-11-29-model-swap-and-hardware-check]]: built the parts this session tested
