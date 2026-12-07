---
title: 2026-11-30 agent lab UI mockup
type: log
tags: [note, ai, software-engineering]
date: 2026-11-30
created: 2026-11-30
updated: 2026-11-30
status: seed
---

# 2026-11-30 agent lab UI mockup

## Goal

I had no access to a machine that can run the model, so instead of capability work we designed
the look of the agent lab interface from [[product-vision]]: one styled static screen of the
first usable view.

## What was done

- Made a static mockup (a picture-like web page, nothing works behind it) of a full "command
  center" screen in a retro-futurist "cassette futurism" style: neon wireframes on a dark
  background, a CRT grid with scanlines, monospace terminal type, and game-menu frames.
- Filled it with a real scenario, not placeholders: model `qwen3:0.6b`, tools nmap, ZAP, shell
  and browser, target Juice Shop.
- Published four colour versions of the same layout to compare side by side: v1 amber (the
  reference), v2 phosphor green, v3 synthwave magenta, v4 blueprint. I picked **v4 blueprint**.
- No UI code went into the repo. The mockups live as Claude artifacts; the links are in the
  project's memory.

## Decisions (and why)

- **Base look: v4 blueprint** (steel-blue schematic lines on navy, bright cyan for what's
  active). It's the one to refine from.
- **Layout: full command center**, every zone visible at once, desktop 16:9.
- **Equip tools like game gear**, into named slots by capability: Recon, Exploit, Shell,
  Browser, Proof, Instructions. It makes "compose the agent" visible.
- **First screen focuses on** the loadout and tool library, the model inside the sandbox, and
  a logs and metrics strip; weights, training and direct comms are tabs on the right rail.
- **The interface stays general-purpose**: it shows a model, tools, data and a target, not
  anything hard-wired to security. Security is the first use, not a built-in limit.
- **Route unchanged:** agent first, with training data coming out of the
  [[expert-iteration]] loop. Reaffirmed, not changed.
- The tiny retro text is fine in a mockup; in the real UI, functional text must be at least
  11px so it stays readable.

## Open questions / next steps

- **Next session (my choice to wait until then):** one clean agent run against OWASP Juice Shop
  on the laptop, fixing the known report bug alongside: the tiny model's summary wrongly says
  example.com succeeded, and `<think>` notes leak into the report. Juice Shop's scoreboard
  shows whether a breach really happened. This is the start of M3 on [[roadmap]].
- Still blocked for the real baseline: the HOME PC isn't set up yet.
- Later (M7): turn the v4 mockup into real UI once the loop works.

## Connections

- [[product-vision]]: the interface this mockup is the first picture of
- [[roadmap]]: M7 is where the mockup becomes real; M3 is the next step
- [[ai-security-lab-project]]: the hub where this session's decision is listed
