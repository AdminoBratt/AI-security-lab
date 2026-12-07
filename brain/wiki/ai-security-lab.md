---
title: AI security lab
type: wiki
tags: [guide, security, ai]
aliases: [the lab, security lab]
created: 2026-11-27
updated: 2026-12-07
source: "[the repo README](../../README.md)"
status: growing
---

# AI security lab

**A free, local AI that attacks my own projects inside a locked-down sandbox, so I can find and fix weaknesses before a real attacker does.**

## Core idea

An open-weight model runs on my own HOME PC and drives real security tools (nmap, nuclei, sqlmap,
semgrep) inside Docker containers on a network with no internet. A scope file lists what it may
touch; everything else is refused. Runs are scored against known bugs, so I can tell whether
fine-tuning the model actually made it better.

Security is the first use, not the only one. The end product is a general-purpose visual agent
lab where any model can be given any tools, data and target ([[product-vision]]); security
comes first because it has clear, checkable wins.

## Key principles

- Only test systems I own or have written permission to test
- Safety is layered: scope guard, isolated network, audit log ([[defense-in-depth]])
- Measure before training: record a baseline score first
- Agent first, training second: better tools come before fine-tuning, and the training data is
  the agent's own proven breaches ([[expert-iteration]])
- Heavy work (model, training) runs on the HOME PC; my daily PC can be weak, and runs a tiny
  model to prove the plumbing. Swapping models is one line in `model.yaml`

## Examples

- Where things live in the repo:
  - `agent/`: the AI's think-act loop, scope guard, tools and audit log
  - `scope.yaml` and `scope.d/`: what the AI may touch
  - `model.yaml`: which model the AI uses; `scripts/check_hardware.py` suggests one that fits
  - `eval/`: the benchmark that scores a run
  - `training/`: dataset builder and LoRA fine-tuning (CPU or NVIDIA GPU)
  - `docs/`: [how it works](../../docs/HOW_IT_WORKS.md), [HOME PC setup](../../docs/HOME_PC_SETUP.md),
    [laptop setup](../../docs/LAPTOP_SETUP.md), [picking a model](../../docs/MODEL_SETUP.md),
    [datasets](../../docs/DATASETS.md), [adding a project](../../docs/ADD_A_PROJECT.md)

## Connections

- [[inversion]]: the lab is inversion turned into a tool
- [[defense-in-depth]]: how the lab keeps itself safe
- [[ai-security-lab-project]]: current status and decisions
- [[product-vision]]: the end product this lab grows into

## Source

- [the repo README](../../README.md)
