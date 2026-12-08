---
title: 2026-12-08 window unfold
type: log
tags: [note, ai]
date: 2026-12-08
created: 2026-12-08
updated: 2026-12-08
status: seed
---

# 2026-12-08 window unfold

## Goal

Instead of the Tooltip pick, make the windows open the way the Center Morph Modal (beui.dev) does
when I press a window's key.

## What was done

- Every window (Character, Bag, Run and the rest) now **unfolds outward from its exact centre**
  when it opens, by key or from the menu ring, and **folds back into its centre** when it closes
  (close button, Esc, or its key again). It uses the pick's timing: 0.43 seconds on a smooth curve.
- With reduced motion switched on in the computer's settings, windows just fade in and out.
- The Tooltip pick is dropped, so no picks are waiting any more.

## Decisions (and why)

- **Only the motion was taken, not the whole component.** The pick is a single pop-up in the middle
  of the screen that blocks everything behind it, and it needs Tailwind and an animation library
  the app doesn't use. My windows are draggable and several can be open at once, so the unfold is
  rebuilt as a few lines of CSS (a "clip-path", like a window blind that opens from the middle) on
  the windows I already have. Same look, nothing new to install.

## Open questions / next steps

- None for the look. The screen's remaining items wait for the first real run on the HOME PC.

## Connections

- [[roadmap]]: M7 row, all look picks are in
- [[2026-12-08-induction-button]]: the pick run earlier the same day
