---
title: 2026-12-05 first HUD interface
type: log
tags: [note, software-engineering, ai]
date: 2026-12-05
created: 2026-12-05
updated: 2026-12-05
status: seed
---

# 2026-12-05 first HUD interface

## Goal

Build the first real piece of the M7 interface through the [[2026-12-05-design-pipeline]]: the
app shell and the Character and Bag windows, with sample data, in the look I picked.

## What was done

- Created the React app in `ui/` (Vite, React 19, TypeScript) with Astryx, hairline, three and
  `@react-three/fiber`, as `docs/DESIGN_PIPELINE.md` says. `astryx init` wrote its guide to `ui/AGENTS.md`.
- My two 21st.dev picks, fetched with the connector: **Particle Galaxy** fills the arena (the
  other dimension behind the lab) and **Gradient Orb** is the agent, in the arena and on the
  Character sheet. Both credited in their files.
- A custom Astryx theme, `arcane` (`ui/src/themes/arcane/`), made from my direction: a dark-fantasy
  alchemist's lab in another dimension, WoW-painterly, glowing runes, deep shadows with vivid glow.
  Stone-dark surfaces, parchment text, one spectral-teal accent; Cinzel for headings, Alegreya Sans
  for text (both free, self-hosted through `@fontsource`).
- The shell from the layout reference: full-screen arena with the orb in the middle,
  top bar with status chips, a left-edge slide-out menu (hairline figures as icons), draggable,
  layered windows with hotkeys (C, B, Esc).
- Character: six gear slots round the orb, tool budget per model (turns red when overloaded),
  model picker. Bag: a grid of the real tool names from `agent/tools.py`, click to equip, and an
  empty MCP section. All sample data, marked so in the top bar.
- Checked with Hallmark's `sloplint` (0 fails) and the unslop rules (colored glows taken off the
  chrome, so the orb carries the light), `astryx doctor` (0 fails), and screenshots at
  desktop and phone size. CI now also builds the interface.

## Decisions (and why)

- A turning ring of glowing runes round the arena orb was tried and removed at my request.
- The other windows (Forge, Socket, Run, Report, History, ...) show in the menu as "later", so the
  layout is visible without placeholder screens.
- Window frames, the bag grid and the menu are custom; what sits inside them is Astryx. Astryx's
  doctor warns about raw elements there; that is on purpose, because Astryx has no game window.
- No backend wiring yet: the screen only shows sample data and can't start anything.

## Open questions / next steps

- My review of the look. Then the next windows (Socket, Run, Report), then wiring to the lab.

## Connections

- [[ai-security-lab-architecture]]: the interface is a new part, `ui/`
- [[product-vision]]: the layout these windows come from
