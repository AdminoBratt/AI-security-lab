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

**Current focus:** M3, recording the baseline score on the GPU PC.

The plan and the live status of every milestone are on [[roadmap]], the single source of truth.
This page doesn't repeat them.

## Key decisions

Newest first. Each links to the log where it was made.

- 2026-11-27: Every dataset gets a card and a verdict in [[datasets]]; raw data stays in
  `training/data/raw/`. First card: the Kaggle attack dataset, verdict `reference`
  ([[2026-11-27-set-up-second-brain]])
- 2026-11-27: The roadmap moved into the brain as [[roadmap]], so the plan updates with the work
  ([[2026-11-27-set-up-second-brain]])
- 2026-11-27: Second brain lives in `brain/` inside the lab repo, browsed in Obsidian, rules
  in [[CONVENTIONS]] ([[2026-11-27-set-up-second-brain]])
- 2026-11-26: Open-weight model trained on my own GPU PC, not a paid API: free, and I have time
- 2026-11-26: Every action goes through a scope guard on an internet-less network

## How I work on it

- [[working-preferences]]: planning, cost, success criteria and explanation style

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
