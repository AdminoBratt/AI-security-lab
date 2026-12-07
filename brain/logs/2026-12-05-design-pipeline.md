---
title: 2026-12-05 design pipeline
type: log
tags: [note, software-engineering, ai]
date: 2026-12-05
created: 2026-12-05
updated: 2026-12-05
status: seed
---

# 2026-12-05 design pipeline

## Goal

Set up a new design pipeline for the real interface (M7) with Hallmark, Astryx, hairline, unslop
and 21st.dev, so every design thread uses it automatically, and drop the old mockup's look while
keeping its layout.

## What was done

- Checked what each tool really is. Hallmark (`nutlope/hallmark`) and unslop (`heydamir/unslop`)
  are Claude Code plugins with design skills. Astryx (`meta/astryx`) is Meta's open-source React 19
  design system on npm, plus a small plugin that points agents at its CLI. hairline is an npm
  library of line figures, not a plugin. 21st.dev is a connector on the claude.ai account and a
  `21st-ui` skill, free tier: unlimited search, 2 component code fetches a day.
- Switched the three plugins on for the repo in `.claude/settings.json` (marketplaces plus enabled
  plugins), so any Claude Code session that opens the repo gets them.
- Wrote `docs/DESIGN_PIPELINE.md`: the stack, the order a design thread follows, and the npm
  installs for when the app is created. Linked it from `CLAUDE.md`.
- Marked `docs/design/agent-lab-hud.html` as a layout reference only and rewrote "The look" on
  [[product-vision]] as "The layout".

## Decisions (and why)

- **The mockup stays, as a layout reference only.** It is the only concrete copy of the
  WoW-style layout (windows, slots, hotkeys) that I want kept; deleting it would lose that. Its
  colours and style no longer count.
- **I pick the look on 21st.dev**, in a bookmark list named `agent-lab` that threads read with
  the connector, instead of Claude choosing a style.
- **npm packages wait for the app.** There is no frontend app yet, so Astryx and hairline get
  installed by the first M7 thread that creates it, not now.
- **The interface is built in parallel** with the backend runs on the HOME PC, instead of after
  the M8 loop works.
- The previous design skills (frontend-design, impeccable, interface-design, ui-ux-pro-max) are no
  longer part of the build rule; they stay enabled in the project settings until I turn them off.

## Open questions / next steps

- Save my picks (components, a theme, maybe a template) in the `agent-lab` list on 21st.dev.
- First M7 thread: create the React app, install the packages, rebuild the HUD layout in the
  picked look.
- Confirm the plugins install from `.claude/settings.json` on the HOME PC's Claude Code (it asks
  to trust the marketplaces once).

## Connections

- [[product-vision]]: the layout the interface keeps
- [[roadmap]]: M7 row updated
- [[2026-12-02-agent-lab-hud-redesign]]: where the layout came from
