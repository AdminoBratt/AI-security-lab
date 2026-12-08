---
title: Product vision
type: map
tags: [note, ai, security]
aliases: [north star, vision, agent lab, end product]
created: 2026-11-28
updated: 2026-12-08
status: growing
---

# Product vision

The end product this whole project builds toward: a visual, hands-on **agent lab** where you
compose an AI agent from parts, put it in a sandbox, and watch it work. Every task should trace
back to one of the eight capabilities below. If a piece of work doesn't move one of them
forward, ask why we're doing it. Stated by me on 2026-11-28
([[2026-11-28-capture-product-vision]]).

This page says **what** we're building and what it feels like to use. The [[roadmap]] says
**in what order** and **how** (its strategy section, agent first and training second, is the
route this vision is served by). Neither replaces the other.

## The big idea: you compose the agent

Think of a workbench or a recording studio mixing desk. Each part of an agent sits on the desk
where you can see it and turn its knobs:

**agent = model + tools + data + target + instructions**

- **Model**: the "brain", an open-weight model you pick
- **Tools**: the "hands", things the agent can do (scan a port, send a web request, run a script)
- **Data**: what it learns from (datasets, and its own past wins)
- **Target**: what it works on, dropped into the sandbox
- **Instructions**: the job you give it

The interface makes every one of these **visible and swappable**. You should be able to change
one part (a different model, one extra tool) and see what changes in the result.

## The drop-in socket: plug in anything to work on (decided 2026-11-30)

The "target" above is really the security flavour of a general slot: **the environment you put
the agent to work against.** The drop-in is what the agent acts **on** (the subject); the tools
are what it acts **with**. Same socket, different thing plugged in. The socket must be easy:
the user plugs in whatever they want, like a wall socket takes a lamp or a kettle without
rewiring the house. Stated by me on 2026-11-30 ({L}).

What can go in the socket, and the win that comes with it:

| Drop-in | What the agent does with it | Win condition |
| --- | --- | --- |
| A security target (Juice Shop, my own project) | Attacks it | A proven breach on the scoreboard |
| A codebase or repo | Reads, edits, runs tests (a coding agent) | Tests pass, the feature works |
| A website or web app | Browses and operates it: QA testing, forms, scraping, automation | The task is done on the page |
| A dataset or documents | Analyzes, extracts from or transforms the files | The output is correct |
| A database | Queries it and reasons over the results | The right answer |
| A live API or service | Calls it to get work done (book, fetch, post) | The action succeeded |
| A simulation or game | Acts in a loop and gets feedback (the classic RL setup) | The score or goal is reached |
| Another agent or a scripted user | Converses or negotiates; used for evals and red-teaming | The objective is met |

How the socket works, whatever is plugged in:

- The drop-in **defines the environment** the sandbox exposes, and the sandbox isolates it.
- The equipped tools are the agent's **only way to touch it**.
- The scope guard **fences** what's allowed ([[defense-in-depth]]).
- The drop-in **carries its own win-condition**, the thing the logs and metrics score the run
  against. Juice Shop's scoreboard is the first one (built 2026-11-30); "tests pass" or "correct
  answer" are others.

Swap the drop-in and its win-check, and the exact same agent, tools and sandbox do a completely
different job. So a drop-in should be one self-contained package: the environment, its scope
entries and its win-checker together.

## Tools from three sources (decided earlier, recorded 2026-11-30)

The tool library takes tools from three places, all equipped into the same slots and all
behind the scope guard:

- **Built-in, curated:** the lab's own tools (`agent/tools.py` today).
- **Custom:** tools the user builds (capability 4).
- **MCP connectors:** off-the-shelf servers from the MCP ecosystem (MCP, the Model Context
  Protocol, is a common plug shape for AI tools, like USB for devices), so the user can plug in
  tools other people already built.

## General-purpose, security first

The lab is general-purpose. In theory any model can be tested with any tools and any data for
any purpose. **Security is the first vertical, not the ceiling.**

We build it with cybersecurity tools and an attacker's mindset first because that gives it real
substance: security has hard, checkable wins (did it break in or not?), ready practice targets
like Juice Shop, and a clear reason to care. Building one vertical properly paves the road. The
sandbox, the tool library, the run log and the win-checker are generic parts, so a later
vertical (say, a coding agent or a data-cleaning agent) reuses them and only brings its own
tools, data and win condition.

Design rule that follows from this: **keep security-specific things in plug-in places** (the
tool library, the datasets, the win-checkers, the practice targets), and keep the core (model
picker, sandbox, run loop, logs, scoring) free of security assumptions where it costs nothing.

## The eight capabilities, mapped to the roadmap

Milestone numbers are from the [[roadmap]]. "Today" means what the repo already does without a
visual interface (from the command line). The interface for all of it is M7.

| # | Capability | Today | Where it lands | Horizon |
| --- | --- | --- | --- | --- |
| 1 | **Pick an open-weight model** | Yes: one line in `model.yaml` picks it (flags and `LLM_MODEL` override for one run); `scripts/check_hardware.py` suggests a size for the machine (2026-11-29) | Picked and scored in M3; a model picker in the M7 interface | Near term |
| 2 | **Place it in a sandbox, visualized** | The sandbox exists (Docker, no internet, scope guard, M0) but you can't see it | M7: a live picture of the sandbox: the model, the targets inside, what's allowed to talk to what. First version done 2026-12-07: the Sandbox window draws each network and its containers from the compose files ([[2026-12-07-sandbox-window]]); not yet whether each container is running | Near term |
| 3 | **Give it tools from a ready-made library** | Eleven built-in tools in `agent/tools.py` (web request, browse, port scan, nuclei, find paths, sqlmap, code scan, read file, Python proof, scoreboard check, report) Loadouts in `loadouts/` (2026-12-03): one bag of tools per purpose, remove a tool by deleting its line; the M7 Bag window will edit these files. MCP plug (2026-12-03): a bag can list `mcp:<server>/<tool>`, and each call asks the operator. ZAP and a headless browser only if runs show the need. M7: a tool shelf to tick on and off | Near term |
| 4 | **Create your own tools** | Done 2026-12-07: a new tool is one small Python file in `loadouts/forged/`, made in the Forge window or by hand; its script runs in the locked prover, so the scope guard still decides what it reaches ([[2026-12-07-forge-own-tools]]) | Tools that aren't Python scripts (a new command-line program) still need a code change in `agent/tools.py` | Done |
| 5 | **Train the model on datasets** | Scripts built: `training/prepare_dataset.py`, `training/train_qlora.py` | M8 expert-iteration loop with M5 fine-tuning inside it (main data: the agent's own proven breaches); M4 public datasets as optional warm-up. A training panel in the interface comes last | Long horizon (heavy) |
| 6 | **Play with and change the weights, visualized** | No | Beyond the current milestones: comes after training works. See below for what this realistically means | Long horizon (heaviest) |
| 7 | **Drop other things into the sandbox** (any environment: a target, repo, website, dataset, database, API, game or another agent; see the drop-in socket above) | Partly: `scripts/add_target.py` adds a project to the sandbox and to scope; Juice Shop's scoreboard is the first win-checker | A drop-in format that bundles environment, scope and win-checker. M7: drag a drop-in into the sandbox picture; scope updates with it | Near term |
| 8 | **Give it instructions and run it** | Yes: `python -m agent --task "..."`, with approval prompts for risky steps; since 2026-12-06 also the screen's Run button, approval card, live Transcript and Stop ([[2026-12-06-connect-screen-to-lab]]) | M7: done 2026-12-07, an instructions box in the Run window ([[2026-12-07-metrics-and-instructions]]) | Near term |

**Why 5 and 6 come last.** They're the heaviest: they need the HOME PC, many runs, and a trusted
score to tell whether a change helped. That matches the roadmap's agent-first order: a good
model with good tools (1, 2, 3, 7, 8) is the biggest early win and needs no training at all,
and the training loop then makes its own data from those runs. Building the knobs for 5 and 6
before the score exists would be like fitting a tuning dashboard to a car that doesn't drive yet.

## What "changing the weights" realistically means (capability 6)

A model's weights are billions of numbers. Turning one by hand does nothing you can see, like
adjusting one grain of sand to reshape a beach. So "play with the weights" will mean working
with the levers that move many of them in a meaningful way:

- **Adapters (LoRA)**: small add-on layers that training produces. Switch them on and off, or
  turn a slider for how strongly one applies, like an effects pedal on a guitar.
- **Checkpoints side by side**: run the same task on two versions of the model and compare.
- **Merging**: blend two adapters (say, one tuned for web apps, one for APIs).
- **Training knobs**: learning rate, how many rounds, which runs to learn from.
- **Looking inside** (later, research-grade): pictures of which parts of the model light up on
  a task. Interesting, but not needed for the lab to be useful.

## What the finished interface feels like

1. Pick a model from a list of downloaded open-weight models.
2. See the sandbox as a box on screen, with the model inside and a wall to the internet.
3. Drag tools from the tool shelf into it, or make a new one.
4. Drag in a target: Juice Shop, or one of my own projects.
5. Type an instruction ("try to read another user's basket") and press Run.
6. Watch the live log: each thought, each tool call, each scope-guard check.
7. Get the result, scored: a proven breach or not ([[working-preferences]], breach focus).
8. Later: feed the wins into training, compare the new model to the old one, keep the better.

## The layout

A static mockup is the **layout reference**: [docs/design/agent-lab-hud.html](../../docs/design/agent-lab-hud.html)
([[2026-12-02-agent-lab-hud-redesign]]). The real build lives in `ui/` ([[2026-12-05-first-hud-interface]]). Since 2026-12-05 only its layout and
interaction model count: a full-screen HUD with a World of Warcraft feel. Its look (the old
"cassette futurism" blueprint style) is dropped; the new look comes from my 21st.dev picks
through the design pipeline in [docs/DESIGN_PIPELINE.md](../../docs/DESIGN_PIPELINE.md)
([[2026-12-05-design-pipeline]]).

- **Layout:** the sandbox (the "arena") fills the screen, with no top bar (dropped 2026-12-08). The
  arena says what's plugged in; the top left corner says whether the sandbox is online. Everything else hides in a
  **menu ring** opened by the Menu button at the bottom centre of the screen (or N).
- **Windows:** each menu item opens a solid, draggable, closable window layered over the arena,
  with game-style keys (C, B, F, S, R, P, H, L, M, T, K; Esc closes). Character, Bag, Forge, Socket,
  Run, Report, History, Transcript, Metrics, Train, Comms.
- **Character:** a game character sheet. The model in the middle (a "thinking orb", click it to
  change its animation), named gear slots around it (Recon, Exploit, Shell, Browser, Proof,
  Instructions), and an info panel with the model, a layered network picture of its weights and
  the swap-model list.
- **Gear:** each slot holds several tools. A **tool budget** sized to the model caps the total and
  turns red when a small model is carrying too many.
- **Bag** holds every tool and the MCP connectors; **Forge** makes a new tool and gives it an
  icon automatically, picked from what the tool does.
- **Socket:** the arena starts with an empty socket. A drop-in appears only once it's dragged in;
  each carries a **win check**, which I can type myself for my own drop-ins.
- **Scope fence:** the Socket shows the fence (what the agent may reach and which kinds of tests
  are allowed, from `scope.yaml` and `scope.d/`) read-only, and the arena draws it around the
  drop-in. A new drop-in of my own only gets in after I type "I own this"; the screen never widens
  the fence any other way.
- **Run:** Start, Pause and a red Stop (the kill switch), with run status in the Run window. When the
  agent wants to do something risky it stops and asks; a card says what, why and the risk, and I
  allow it once or deny it.
- **Report:** opens when a run ends. The verdict, the proof, the steps that got it in, and what to
  fix in my project. Things it only flagged are listed apart as "does not count". A button reruns
  the attack to check my fix.
- **History:** every past run with its result and whether it became training data, plus bars of
  proven breaches per model version, to answer "did training make it better?".
- **When it becomes real:** functional text at least 11px.

## What doesn't change

- Only my own systems, always inside the scope file and the sandbox. A custom tool or a new
  target never gets around the scope guard ([[defense-in-depth]]).
- Free and local works out of the box: open-weight models on the HOME PC. For a verdict I trust on my
  own apps I pick a capable hosted model with my own key (since 2026-12-08, [[2026-12-08-capable-brain-pivot]]).
- A run counts only when it proves a breach (in the security vertical). Other verticals will
  need their own equally strict "did it really work" check.

## Related

- [[roadmap]]: the order and the milestones this vision is delivered through
- [[ai-security-lab-project]]: the hub: status, decisions, open questions
- [[ai-security-lab-architecture]]: the parts that exist today, which the interface will show
- [[ai-security-lab]]: what the lab is in depth
- [[expert-iteration]]: the training loop behind capability 5, fed by the agent's own proven breaches
