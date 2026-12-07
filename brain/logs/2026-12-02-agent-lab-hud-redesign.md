---
title: 2026-12-02 agent lab HUD redesign
type: log
tags: [note, ai, software-engineering]
date: 2026-12-02
created: 2026-12-02
updated: 2026-12-03
status: seed
---

# 2026-12-02 agent lab HUD redesign

## Goal

I was on a weak PC, so the session went to design again: rework the v4 blueprint mockup from
[[2026-11-30-agent-lab-ui-mockup]] into a game-like screen where the sandbox is the whole view and
everything else hides in a menu. It ended with a new design baseline.

## What was done

- **The sandbox is the whole screen now**, as a grid, with the top status bar kept (its SANDBOX
  ONLINE chip switches online and offline). Everything else moved into a **menu that slides out
  from the left edge** when you hover there.
- **Menu items open windows** with a solid background (no grid) that can be dragged, closed and
  layered: Character, Bag, Forge, Socket, Transcript, Metrics, Train, Comms. Keys work like a
  game: C, B, F, S, L, M, T, K, and Esc closes the front window.
- **Character** is like a World of Warcraft character sheet: the model in the middle, gear
  slots around it (Recon, Exploit, Shell on the left; Browser, Proof, Instructions on the right),
  and an info panel with the model in use, its weights and the swap-model list.
- **Weights** are drawn as a small layered network diagram (input, two hidden layers, output),
  after a sketch I sent; line thickness is the weight and hovering a node lights its links.
- **Bag** holds all tools plus MCP connectors. **Forge** is a form to make my own tool; it lands
  in the Bag.
- **The agent is a "thinking orb"** from the open-source
  [thinking-orbs](https://github.com/Jakubantalik/thinking-orbs) library: a dotted globe with nine
  animations. Clicking the orb switches the animation; the sandbox orb follows.
- **The menu icons are line drawings** from the open-source
  [hairline](https://github.com/lucasmarkes/hairline) library that move when the mouse passes;
  Character's icon is a small thinking orb. Hairline was tried inside the windows too, then taken
  out: it lives only in the menu.
- **Socket:** the general drop-in slot. The arena starts with an empty socket; a drop-in shows up
  only once it's dragged (or clicked, or a file dropped) into the arena, and Unplug empties it.
  Eight examples, each with its own win check.
- **Win check editor** in the Socket window: I type what proves a run succeeded and save it to
  whatever is plugged in.
- **Tool budget:** each slot can hold several tools, and a meter caps the total by model size.
- The baseline file is in the repo at [docs/design/agent-lab-hud.html](../../docs/design/agent-lab-hud.html)
  (open it in a browser; it loads the two libraries from a CDN). The published copy is the
  "Agent Lab Command Center" artifact.

- **Follow-up 2026-12-03:** every tool icon is now a hairline drawing too (Bag items and gear
  slots), so all icons in the interface are hairline. Each tool has its own drawing, for example
  nmap a radar dish, sqlmap a server cabinet, hydra a padlock. A tool made in the Forge gets its
  icon automatically: the Forge matches words in its name and description ("jwt" gives a padlock,
  "sql" a server cabinet) and falls back to its slot's drawing. In the real app the model could
  draw a brand-new figure instead, with hairline's own drawing skill.

- **Follow-up 2026-12-03, the run itself:** I asked what the design was missing big picture. The
  answer: it showed how to build an agent but not what happens during and after a run. Four
  windows and pieces were added. **Run** (R): Start, Pause, a red Stop as the kill switch, and a
  card when the agent asks permission for something risky (allow once or deny). **Report** (P):
  the verdict, the proof, how it got in, what to fix, flags that don't count, and a rerun button
  to check the fix. **History** (H): past runs and proven breaches per model version. **Scope
  fence**: shown read-only in the Socket and drawn around the drop-in in the arena; a new drop-in
  of my own needs me to type "I own this" first. The mockup plays a pretend run so it can be
  clicked through.

## Decisions (and why)

- **This screen (published version 12) is the new design baseline**, replacing the 2026-11-30
  command-center layout. Version 13 is the same screen with a small safety fix (typed names are
  escaped before they're shown), so nothing visible changed.
- **Six slots are not a tool limit.** The real limit is how many tool descriptions the model can
  keep in its working memory (context): a tiny model gets confused past about 5 to 10 tools, a big
  one handles dozens. So each slot holds a list, and a **tool budget** grows with the model (rough
  mockup guesses: 0.6b = 6, 1.7b = 10, 4b = 16, 14b = 32). It turns red when overloaded.
- **The drop-in socket is one general slot**, and Juice Shop is just its security flavour. The
  arena shows a drop-in only once it's plugged in, so what the agent works against is always a
  deliberate choice.
- **Every drop-in carries a win check**, the automatic referee that decides if a run succeeded.
  Ready drop-ins ship one (Juice Shop's is the scoreboard diff the lab already uses); for my own
  drop-ins I type it myself. It's the breach-focus rule built into the tool, and it decides which
  runs become training data in [[expert-iteration]].
- **Libraries I asked for:** hairline for the menu icons, thinking-orbs for the agent. Both are
  free (MIT licence) and load from a CDN.
- **The screen never widens the scope.** It shows the fence and adds exactly one confirmed
  drop-in at a time, mirroring `scripts/add_target.py`'s "I own this" prompt, because the scope
  guard is the lab's main safety line.
- **Risky steps ask first, inside the run.** The agent already pauses for approval in the terminal;
  the UI turns that into a card so a run can't quietly do something I'd regret.

## Open questions / next steps

- The tool budget numbers are guesses; real ones come from testing each model on the HOME PC.
- A typed win check is only text in the mockup. The real one needs a format a machine can run
  (a test command, "this URL returns this", "the answer matches"), which ties into the open
  question about the drop-in package on [[ai-security-lab-project]].
- Next real step is unchanged: M3 baseline on the HOME PC ([[roadmap]]). The mockup becomes real UI
  in M7.

## Connections

- [[product-vision]]: the look section now describes this baseline
- [[2026-11-30-agent-lab-ui-mockup]]: the earlier layout this replaces
- [[roadmap]]: M7 row updated
- [[ai-security-lab-project]]: the hub where this session's decisions are listed
