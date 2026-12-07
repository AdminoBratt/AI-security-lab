---
title: 2026-12-07 saved bags
type: log
tags: [note, software-engineering, ai]
date: 2026-12-07
created: 2026-12-07
updated: 2026-12-07
status: seed
---

# 2026-12-07 saved bags

## Goal

The last of "make the screen's edits real" in [[2026-12-06-whats-left]]: the Bag should save and
load bags of tools, so I never edit a loadout file by hand ([[working-preferences]]: the screen does it).

## What was done

- **Saved bags** in the Bag window lists every bag in `loadouts/` (web-breach, code-review and my
  own); picking one equips exactly its tools.
- **Save bag** writes what's equipped as `loadouts/<name>.yaml`, which also works from the command
  line (`python -m agent --loadout loadouts/<name>.yaml`).
- Tested in a browser: saving over `web-breach` is refused, a new bag saves, shows in the list and
  loads in the agent; equipping `code-review` swaps to its 3 tools.

## Decisions (and why)

- **The screen never overwrites a hand-written bag.** Bags it writes start with a "Saved from the
  screen" line; any other file is left alone, so the notes in `web-breach.yaml` can't be lost.
- **MCP tools stay command-line only.** Each needs its own server command, which the Bag doesn't set.

## Open questions / next steps

- Frontend left: the waiting picks (Tooltip, Induction Button), a live sandbox picture, scheduling.

## Connections

- [[2026-12-07-forge-own-tools]]: forged tools show in the same Bag
