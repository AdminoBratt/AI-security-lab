---
title: colibri
type: wiki
tags: [note, ai, security]
aliases: [colibri inference engine, MoE expert streaming]
created: 2026-12-13
updated: 2026-12-13
source: "https://github.com/JustVugg/colibri"
status: seed
---

# colibri

**An inference engine that runs a model far bigger than your RAM or VRAM by keeping only the hot parts on the GPU and streaming the rest from disk.**

## Core idea

Modern "mixture of experts" (MoE) models are huge in total but only use a few small "experts"
per word. colibri exploits that: it keeps the always-used (dense) layers and the hottest experts
on the GPU, warm ones in RAM, and leaves the cold majority on the disk, reading an expert only
when the model actually asks for it. So a 35-billion-parameter model runs on an 8 GB graphics
card that could never hold it all at once. It uses the GPU through **Vulkan**, which works on
any card including AMD, so it needs no NVIDIA/CUDA or ROCm. The trade-off is speed: answers come
at a few tokens per second because the disk is the bottleneck.

## Key principles

- Hot on the GPU, warm in RAM, cold on disk — placement decided per model by `coli plan`
- Vulkan backend means it runs on the hardware you already own, AMD included
- Exposes OpenAI- and Anthropic-compatible HTTP endpoints, so existing tools point straight at it
- Runs on the host (for the GPU); a sandboxed caller reaches it via `host.docker.internal`
- Slow but capable: trades tokens/second for the ability to run a much smarter model for free

## Examples

- On the HOME PC (AMD RX 5700, 8 GB), colibri ran Qwen3.6-35B at ~6 tokens/second and the agent
  proved its first real Juice Shop breaches — where the only free models that fit before
  (`qwen3:4b`) were too weak.
- It plugs into this lab as a hosted endpoint: the model gateway forwards to it on the host, so
  no new component is needed, only a one-line widening of the gateway's allow-list.

## Connections

- [[ai-security-lab]]: colibri is the free, local "brain" that drives this lab's attacking agent
- [[expert-iteration]]: a capable-enough local model makes the self-improvement loop runnable with no paid API
- [[2026-12-13-colibri-first-local-breach]]: the run that proved it end to end

## Source

- https://github.com/JustVugg/colibri (Apache-2.0)
