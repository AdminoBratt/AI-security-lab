---
title: 2026-12-06 spotlight window frames
type: log
tags: [note, software-engineering, ai]
date: 2026-12-06
created: 2026-12-06
updated: 2026-12-06
status: seed
---

# 2026-12-06 spotlight window frames

## Goal

Start restyling the menu and windows from the five picks I saved in the `AI-LAB` list on
21st.dev, beginning with the navigation bar and the spotlight card.

## What was done

- **Window frames** now use the Spotlight Card pick: a glow runs along each window's edge where
  the pointer is, with a soft bloom outside it. The colour shifts from teal on the left of the
  screen to violet on the right; the front window glows fully, those behind it dimly. The old lit
  corner marks are gone.
- The **Circular Navigation Bar** couldn't be fetched: today's free quota had only one fetch
  left, and it went to the spotlight card. It is first in line for tomorrow.
- The other picks (Dark Grid, Tooltip, Induction Button) and where each goes are listed under
  "Waiting to be fetched" in `docs/DESIGN_PIPELINE.md`.

## Decisions (and why)

- One pointer listener for all windows sets the glow position as page-wide CSS variables, instead of
  one per window as in the original component.

## Open questions / next steps

- Tomorrow: fetch the Circular Navigation Bar and rebuild the menu from it, then one more pick.

## Connections

- [[2026-12-05-socket-run-report-windows]]: the windows these frames wrap
