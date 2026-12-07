---
title: 2026-12-07 menu ring and bag cards
type: log
tags: [note, software-engineering, ai]
date: 2026-12-07
created: 2026-12-07
updated: 2026-12-07
status: seed
---

# 2026-12-07 menu ring and bag cards

## Goal

Use today's two free 21st fetches on the next picks from my `AI-LAB` list: the Circular Navigation
Bar for the menu and Dark Grid for the Bag.

## What was done

- **Menu ring** (Circular Navigation Bar): the thin strip on the left is gone. A Menu button in the
  top bar, or the N key, opens a ring of all the windows over a dark veil, with a close button in the
  middle. Hovering a window fills its circle with teal; windows not built yet are dimmed and say
  "later". Esc or a click outside closes it; picking a window opens it and closes the ring.
- **Bag cards** (Dark Grid): the Bag is now two columns of cards. Each has its figure in a small box,
  the tool's name, a tag with its slot (or "Equipped"), and a line on what it does. On hover a soft
  sheen and four glowing corner marks appear; equipped cards have a teal edge.
- Both quotas are used for today. Tooltip and Induction Button are next.

## Decisions (and why)

- **Rebuilt without the pick's libraries.** The originals use framer-motion, lucide icons, Next.js
  links and Tailwind; the same effect here is plain CSS, the hairline figures and the arcane theme
  colours, so no new packages.
- **Hairline border, no glow, on the ring**: the design check flagged border plus shadow as muddy.

## Open questions / next steps

- Fetch Tooltip (bag items and gear slots) and Induction Button (Start and Stop) next.

## Connections

- [[2026-12-06-spotlight-window-frames]]: the first of my picks, on the window frames
- [[ai-security-lab-architecture]]: the interface part these change
