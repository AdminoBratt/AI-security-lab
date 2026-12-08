---
title: Expert iteration
type: wiki
tags: [framework, ai, security]
aliases: [self-improvement loop, keep the wins, breach gym loop]
created: 2026-11-28
updated: 2026-12-08
source: own thinking
status: seed
---

# Expert iteration

**Let a model try a task many times, keep only the attempts a strict checker confirms worked, train it on those, and repeat.**

## Core idea

Instead of collecting training data first, you make it by running the model. Each round, a
checker throws away every failed or faked attempt, and the model is fine-tuned on what's left.
The tuned model wins more often, so the next round has more and harder wins to learn from. It's
like a chess player who studies only the games they actually won, then plays again.

The model is only half of it. Good tools and a good work structure make the first rounds win
more often, which gives the loop more to learn from, so they come before any training.

## Key principles

- **The checker is the whole game.** A sloppy checker rewards fake wins, and the model learns
  to fake. Make it machine-checkable ("read the secret file", "solved challenge X").
- **Measure first.** Score the untrained model so each round has to beat a real number.
- **Tools and structure before training.** They're cheap and raise the win rate right away.
- **Keep only wins, never near-misses.** Quality beats quantity for fine-tuning.
- **Reinforcement learning comes later.** Training directly on the checker's yes/no is
  stronger but riskier, so it waits until the checker is trustworthy.

## Examples

- In this project the loop is roadmap milestone M8: the agent attacks Juice Shop, its
  scoreboard is the checker, and only proven-breach transcripts go to the trainer
  ([[roadmap]], decided in [[2026-11-28-agent-first-training-route]]). The trainer runs on the CPU for
  the proof of concept (`training/train_cpu.py`) or on an NVIDIA GPU (`training/train_qlora.py`).
- The filter is code, not judgment: a run is kept only if its saved scoreboard proof lists a newly
  solved challenge. A run where the model *claimed* a critical bug but the scoreboard shows
  nothing is dropped ([[2026-12-03-m8-training-data-plumbing]]).
- My own apps have no scoreboard, so their checker is a referee of secret markers: text planted where
  a stranger must never reach, which counts only when the app itself hands it to the agent. Its wins go
  into the same proof the filter reads, so the loop can learn on my apps too
  ([[2026-12-08-breach-referee]]).
- The loop runs on a small model first, to see how far rounds of it can push a small model before
  paying for a bigger one; the first round is a proof of concept of the software on the CPU
  ([[2026-12-07-small-model-strategy]]).

## Connections

- [[data-sources]]: the practice targets the loop runs against, and the loop step by step
- [[roadmap]]: where the loop sits in the work order and why tools come first
- [[ai-security-lab]]: the lab that runs the loop
- [[product-vision]]: the loop is how capability 5 (train the model) gets its data
- [[ai-security-lab-project]]: the hub where this route is recorded as a decision

## Source

- Own thinking, from planning the lab's training route. The technique is known in AI research
  as expert iteration or rejection-sampling fine-tuning.
