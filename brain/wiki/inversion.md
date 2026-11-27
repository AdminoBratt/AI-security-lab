---
title: Inversion
type: wiki
tags: [mental-model, psychology, security]
aliases: [think backward]
created: 2026-11-27
updated: 2026-11-27
source: own thinking
status: seed
---

# Inversion

**Solve a problem backward: instead of asking how to succeed, ask what would guarantee failure, then avoid it.**

## Core idea

Our minds are good at building plans forward and bad at spotting the holes in them. Flipping the
question ("how would this go wrong?") makes the holes visible. The mathematician Carl Jacobi
summed it up as "invert, always invert", and Charlie Munger made it famous as a thinking tool.
In security it's the whole job: you protect a system by thinking like the person breaking it.

## Key principles

- State the goal, then state its opposite ("keep my app safe" → "how would I break in?")
- List the ways to reach the opposite, as concretely as you can
- Avoid or block each one; that list *is* your plan
- Use it alongside forward planning, not instead of it

## Examples

- Planning work backward from the outcome, which is how this project is planned.
- Pointing the [[ai-security-lab]] agent at your own app is inversion as a tool: it asks
  "how would I break this?" so you can fix the answer.

## Connections

- [[defense-in-depth]]: inversion finds the gaps; layers fill them
- [[system-1-and-system-2]]: inversion is a deliberate System 2 habit that catches System 1's blind spots

## Source

- Own thinking; idea attributed to Carl Jacobi and popularised by Charlie Munger
