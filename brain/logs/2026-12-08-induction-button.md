---
title: 2026-12-08 induction button
type: log
tags: [note, ai]
date: 2026-12-08
created: 2026-12-08
updated: 2026-12-08
status: seed
---

# 2026-12-08 induction button

## Goal

The daily pick run: build two of my waiting 21st picks into the screen, Tooltip and Induction
Button ([[2026-12-07-menu-ring-and-bag-cards]] did the previous two).

## What was done

- **Induction Button** (21st id 25592) is now Start and Stop in the Run window: electric arcs
  crawl around the button's edge, thicken on hover and flash when pressed. Start is cyan, Stop red,
  so the two can't be mixed up. Disabled buttons dim and calm their arcs; with reduced motion the
  arcs hold still.
- Only the button's own shader was kept. The published demo was a whole page in a frame loading
  fonts and scripts from the internet; that's dropped, so the screen still works fully offline.
- **Tooltip** (id 206) wasn't fetched: the free 21st limit (2 a day) was already used up for
  today, so it waits until tomorrow.

## Decisions (and why)

- **Colour by meaning.** The pick's cyan stays for Start; Stop reuses the same arcs in red, the
  usual "danger" colour, instead of a second effect.

## Open questions / next steps

- Tooltip tomorrow, the last waiting pick. (Later the same day I swapped it for the window
  unfold: [[2026-12-08-window-unfold]].)

## Connections

- [[roadmap]]: M7 row, Tooltip is the last look pick
