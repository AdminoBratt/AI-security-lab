---
title: 2026-12-13 colibri runs a bigger model - first FREE local breach
type: log
tags: [note, security, ai]
date: 2026-12-13
created: 2026-12-13
updated: 2026-12-13
status: seed
---

# 2026-12-13 colibri runs a bigger model - first FREE local breach

## Goal

Test the [colibri](https://github.com/JustVugg/colibri) inference engine as a way to run a much
bigger local model than `qwen3:4b` on the HOME PC, point the lab at it, run one Juice Shop breach,
and measure speed and whether it gets further than the 4B (which proved 0, see
[[2026-12-12-first-breach-attempt]]).

## What was done

- **Installed colibri** (prebuilt v2.4.0 Windows Vulkan build, checksum-verified) to
  `C:\Users\nystr\colibri`. No pip package - it's a C engine. It detected the AMD RX 5700 via
  Vulkan 1.4 and picked its `qwen36` engine.
- **Model:** `qwen36-35b` (Qwen3.6-35B-A3B, 23 GB), chosen because it supports tool-calling
  (which the agent loop needs; inkling/olmoe don't) and is a real step up from 4B. Streams experts
  from disk, ~5.4 GB resident + GPU VRAM.
- **Wiring (this PR):** colibri runs on the HOST for Vulkan; the sandboxed agent reaches it through
  the existing model-gateway. Widened the gateway URL rule to also allow
  `http://host.docker.internal:<port>` (same trust as localhost = this machine; external http still
  blocked), added `extra_hosts` to the model-gateway service, and registered colibri in
  `hosted_models.json` (what the Character picker writes). colibri also needs
  `COLI_ALLOWED_HOSTS=host.docker.internal` or it 403s the gateway's Host header.
- **Breach:** `web-breach` loadout, `--auto-approve`, through the full sandbox chain.

## Result

- **2 proven breaches on Juice Shop's own scoreboard:** `Login Admin` and `Password Strength`
  (logged in as `admin@juice-sh.op` with the weak default password, verified admin access via
  `/rest/admin/application-configuration`). It also ran sqlmap, correctly found no SQLi on that
  endpoint, and pivoted to default creds - genuine multi-step reasoning. 5 challenges flipped total.
- **Speed:** ~6 tok/s decode (423-token gen in 70 s; short bursts ~4.8). The breach run was 13 steps
  / 14 model calls in ~31 min (~130 s/call as context filled toward the 4096 cap).
- **vs qwen3:4b:** the 4B proved 0 and crashed at the 900 s timeout (8-15 min/step). The 35B via
  colibri proved real breaches, faster per step, and finished cleanly. The free local path works.

## Problems solved

- 23 GB download stalled once at 9.5 GB (flaky link); killed the hung process and re-ran `coli setup`
  to resume (colibri downloads are resumable) - no re-download.
- Gateway 403 "Host header host.docker.internal not allowed" -> relaunched `coli serve` with
  `COLI_ALLOWED_HOSTS` set (and `--model-id qwen3.6-colibri` to match the request name).

## Decisions and why

- **colibri is the free-path brain for the HOME PC.** It sidesteps the 8 GB-VRAM / 16 GB-RAM ceiling
  by streaming a 35B MoE from disk on the AMD GPU, and it works. This revives the fully-free local
  path that [[2026-12-12-first-breach-attempt]] had written off as blocked on the model.

## Next steps

- Use this as the M3 baseline brain. Consider a longer/harder task set and a bigger context.
- Decide if a faster/larger model is worth it (RAM is the squeeze with the Docker stack up).
