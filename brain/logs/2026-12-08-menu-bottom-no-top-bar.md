---
title: 2026-12-08 menu at the bottom, no top bar
type: log
tags: [note, ai]
date: 2026-12-08
created: 2026-12-08
updated: 2026-12-08
status: seed
---

# 2026-12-08 menu at the bottom, no top bar

## Goal

Move the Menu button to the lower centre of the screen and remove the top bar.

## What was done

- The **Menu button** now sits at the bottom centre of the screen. It still opens the menu ring;
  N still toggles it and Esc still closes it.
- The **top bar is gone**. Of what it showed, only "Sandbox online / offline" and the "Sample data"
  badge had no other home, so they moved to the top left corner of the screen; the small dot
  is grey when the sandbox is offline and green when it's online. The rest is already
  shown elsewhere: the socket in the arena, the model in the Character window, the run state in
  the Run window. "Scope guard on" was always on (it can't be switched off), so it was dropped.
- Windows can now be dragged right up to the top edge, since no bar sits there any more.

## Decisions (and why)

- **Keep the "Sample data" warning.** Without it there'd be no way to tell a scripted sample run
  from a real one, so it moved instead of disappearing.

## Open questions / next steps

- None. The screen's remaining items wait for the first real run on the HOME PC.

## Connections

- [[roadmap]]: M7 row
- [[2026-12-07-menu-ring-and-bag-cards]]: the menu ring this button opens
