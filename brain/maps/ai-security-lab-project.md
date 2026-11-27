---
title: AI security lab project hub
type: map
tags: [note, security, ai]
aliases: [project hub, the project]
created: 2026-11-27
updated: 2026-11-27
status: growing
---

# AI security lab project hub

The one page to open for the state of the project: what it is, where it stands, what was
decided and why. Claude keeps it current at the end of every work session (see the repo's
`CLAUDE.md`). For *what the lab is* in depth, read [[ai-security-lab]].

## Goal

A free, local, open-weight AI that attacks my own projects inside an isolated sandbox and
helps me harden them, plus an interface to point it at any of my projects.

## Status

| Milestone | Status |
| --- | --- |
| M0 Foundation: sandbox, scope file, practice apps, local model | Built, start it on the GPU PC |
| M1 Scanners in CI | Built, copy to other projects |
| M2 Agent on base model | Built, run on the GPU PC |
| M3 Benchmark: record a baseline score | Built, baseline not yet recorded |
| M4 Dataset | Built, add data on the GPU PC |
| M5 Fine-tune (QLoRA) | Built, needs the GPU |
| M6 Attack and fix loop | Next |
| M7 Dashboard | Later |
| Second brain (this vault) | Set up 2026-11-27 |

## Key decisions

Newest first. Each links to the log where it was made.

- 2026-11-27: Second brain lives in `brain/` inside the lab repo, browsed in Obsidian, rules
  in [[CONVENTIONS]] ([[2026-11-27-set-up-second-brain]])
- 2026-11-26: Open-weight model trained on my own GPU PC, not a paid API: free, and I have time
- 2026-11-26: Every action goes through a scope guard on an internet-less network

## How it's built

- [[ai-security-lab-architecture]]: the parts, the diagram and the safety boundaries

## Ideas the project is built on

- [[defense-in-depth]]: how the lab keeps itself safe
- [[inversion]]: the lab attacks my projects so I can fix them first

## Open questions

- Which GPU (and how much VRAM) the GPU PC has, which decides the model size
- Which of my projects to test first

## Logs

- [[2026-11-27-set-up-second-brain]]
