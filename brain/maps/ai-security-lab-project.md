---
title: AI security lab project hub
type: map
tags: [note, security, ai]
aliases: [project hub, the project]
created: 2026-11-27
updated: 2026-12-12
status: growing
---

# AI security lab project hub

The one page to open for the state of the project: what it is, where it stands, what was
decided and why. Claude keeps it current at the end of every work session (see the repo's
`CLAUDE.md`). For *what the lab is* in depth, read [[ai-security-lab]].

## Goal

An AI that attacks my own projects inside an isolated sandbox and helps me harden them, plus an
interface to point it at any of my projects. For my own apps the brain is a capable hosted model;
the free, local, open-weight version stays a working proof of concept (changed 2026-12-08).

**North star: [[product-vision]].** The end product is a general-purpose, visual agent lab:
pick a model, sandbox it, give it tools, train it, tune it, drop in targets, instruct it.
Security is the first vertical that gives it substance, not the ceiling.

## Status

**Current focus (2026-12-13): done for Juice Shop, for free.** [[colibri]] streams a 35B MoE on the AMD
GPU and proved 2 real breaches on Juice Shop's scoreboard (`Login Admin`, `Password Strength`) at
~6 tok/s - the first proven breach, local and free, no paid API ([[2026-12-13-colibri-first-local-breach]]).
Next: use it as the M3 baseline and point it at one of my own apps with a referee.

**Earlier focus:** the first proven breach on one of my own apps, with a capable brain. On 2026-12-08
the local train-and-fine-tune path was parked: my hardware can't give a verdict I'd trust, so running
everything on my own PC stays a proof of concept for anyone with better hardware
([[2026-12-08-capable-brain-pivot]]). The rig is complete: the Character picks a hosted model such as
Claude's API, its key held by a model gateway ([[2026-12-08-hosted-models]]); the Socket puts my app in
scope and sets a referee of secret markers ([[2026-12-08-breach-referee]]); Report and History show the
proven breaches. Everything below the brain is built and merged: the tools and bags, the training
plumbing and network locks, and the screen in `ui/` with all my look picks in.
**Next:** add my API key and run "The quick loop, from the screen" (`docs/ADD_A_PROJECT.md`) against
one of my own apps on the HOME PC. What's left is horsepower (the key, or better hardware), not
software. A clean pass means "nothing this agent knew to try got through", not airtight. Status
checked 2026-12-08.

**Update 2026-12-12 (first live breach attempt):** the engine is proven end to end against Juice Shop -
loop, tools, sqlmap, the SQLi approval gate, sandbox isolation and the scoreboard referee all worked.
No breach was proven, and the blocker is purely the brain: **Claude's API refuses offensive prompts**
(so it can't be the recommended hosted brain), and the local `qwen3:4b` is too weak and too slow on the
HOME PC's CPU. The next step is choosing the brain - a capable non-Claude hosted model (recommended), a
rented cloud GPU with a bigger open model, or local fine-tuning. One bug fixed on the way: Sonnet 5.5
rejects the `temperature` param (`agent/llm.py`) ([[2026-12-12-first-breach-attempt]]).

The plan and the live status of every milestone are on [[roadmap]], the single source of truth.
This page doesn't repeat them.

## Key decisions

Newest first. Each links to the log where it was made.

- 2026-12-14: **Showcase by replay, not by live recording.** The Transcript replays a saved proven run in
  a set length (15 s for the README GIF), so the recording repeats exactly with no 30-minute wait.
  [[2026-12-14-breach-replay]]
- 2026-12-13: **colibri is the free HOME PC brain.** It streams a 35B MoE (Qwen3.6) from disk on the
  AMD RX 5700 via Vulkan and proved real Juice Shop breaches at ~6 tok/s, where qwen3:4b proved 0. The
  fully-free local path is viable for the baseline - no paid API needed. It plugs in as a hosted
  endpoint the gateway reaches on the host ([[2026-12-13-colibri-first-local-breach]]).
- 2026-12-12: **The capable hosted brain cannot be Claude's API.** Its safety layer refuses
  offensive-security prompts against a recognizable vulnerable app, even with honest authorized-test
  framing; we won't jailbreak around it. Overturns the Claude default from 2026-12-08. The hosted brain
  must be a provider whose terms permit security testing. Also: `qwen3:4b` locally is too weak and too
  slow on the HOME PC CPU to breach Juice Shop. The engine itself is proven working; fixed a
  `temperature` compat bug in `agent/llm.py` ([[2026-12-12-first-breach-attempt]])
- 2026-12-11: going public: MIT licence, an authorized-testing-only note, and commit history
  rewritten to the GitHub no-reply email ([[2026-12-11-pre-public-audit]])
- 2026-12-10: the README is the project overview, the first thing GitHub shows; the setup manual moved to `docs/GETTING_STARTED.md`
- 2026-12-08: **A capable brain for my own apps; local training parked.** For a verdict I can trust,
  a capable hosted model drives the agent, hunting where a stranger's input meets my app (sign-up,
  login, payments, uploads, admin). Claude's API is the recommended default: paid per use, billed
  apart from a Pro plan, with my own key added when I want to run. Local running and training stay a
  proof of concept; the GGUF step and the small-model ceiling are parked. The rig is complete; what's
  left is horsepower. A clean pass is confidence, not a guarantee ([[2026-12-08-capable-brain-pivot]])
- 2026-12-08: **A hosted model is a button.** A hosted model (Claude's API or any OpenAI-compatible one) is added and picked in the
  Character window; its key lives in the gitignored `hosted_models.json` and only a model gateway
  uses it, so the agent stays without internet ([[2026-12-08-hosted-models]])
- 2026-12-08: **My own apps are judged by secret markers.** I plant a long random marker where a
  stranger must never reach; a breach is proven only when the app itself hands it to the agent, before
  the model ever wrote it. One shape covers reading other users' data, reaching admin pages and
  reading server files; changes the agent makes (writes) aren't covered yet ([[2026-12-08-breach-referee]]).
- 2026-12-08: **Menu button at the bottom centre, no top bar.** The sandbox online/offline line moved to
  the top left corner (green dot when online); the "Sample data" badge and empty-socket text are gone ([[2026-12-08-menu-bottom-no-top-bar]]).
- 2026-12-08: **Windows unfold from their centre instead of a Tooltip pick.** The Tooltip pick is
  dropped; opening and closing get the Center Morph Modal motion ([[2026-12-08-window-unfold]]).
- 2026-12-07: The PoC trains on the seed tasks when no run proved a breach; the pipeline is proven
  first, the model later. CPU training takes under a minute on the PoC set; Ollama 0.6.8 needs a GGUF
  conversion for Qwen3 ([[2026-12-07-home-pc-poc-run]])
- 2026-12-07: **The GPU PC is renamed the HOME PC.** Its AMD card can't be used for training, so the
  name now says what it is, not what it does ([[2026-12-07-home-pc-rename]]).
- 2026-12-07 (parked 2026-12-08, see above): **Find the small model's ceiling first, and the proof of concept proves the software,
  not the model.** Train a small model to be as good as it can get at breaching; only then choose a
  bigger model, another model, more data or deeper weight changes. The PoC shows the chain works
  end to end (run, keep proven runs, train on the CPU, export, load back); a rented GPU only for the
  real thing. colibri (a big-model engine that runs on my AMD card) is shelved until the small model
  proves too weak ([[2026-12-07-small-model-strategy]])
- 2026-12-07: **Fine-tuning runs on the CPU for the proof of concept.** `training/train_cpu.py`
  (transformers + peft) works on any PC, the AMD card included, just slowly; `train_qlora.py` stays
  for a rented NVIDIA GPU. The export is a merged model folder for Ollama ([[2026-12-07-cpu-training]])
- 2026-12-07: **The Socket can put my own project in scope, no commands.** After I type "I own
  this", its Add to scope button has the bridge run `scripts/add_target.py`, with the same checks
  as the command line. Replaces the 2026-12-05 rule below ([[2026-12-07-socket-scope-command]])
- 2026-12-07: **My own tools are Python scripts that run in the prover.** A forged tool is one file in
  `loadouts/forged/`; it runs exactly like `run_python`, so it gets the same network lock instead of
  a new way out ([[2026-12-07-forge-own-tools]])
- 2026-12-06: **The screen reaches the agent through files, not a network port.** A bridge inside the
  toolbox runs the normal `python -m agent`, so the scope guard and network locks stay as they are
  ([[2026-12-06-connect-screen-to-lab]])
- 2026-12-05 (replaced 2026-12-07, see above): **The screen can't widen the scope fence.** A drop-in outside `scope.yaml` can be plugged
  in but not run until `scripts/add_target.py` adds it ([[2026-12-05-socket-run-report-windows]])
- 2026-12-05: **The look is a dark-fantasy alchemist's lab.** My picks (Particle Galaxy for the arena,
  Gradient Orb for the agent) plus a custom `arcane` theme; the interface lives in `ui/`
  ([[2026-12-05-first-hud-interface]])
- 2026-12-05: **New design pipeline; the mockup keeps only its layout.** The look comes from my
  21st.dev picks, built with Astryx components and hairline icons, checked by Hallmark and unslop
  (`docs/DESIGN_PIPELINE.md`). The old "cassette futurism" look is dropped; the WoW-style HUD
  layout stays. The interface is built in parallel with the backend runs
  ([[2026-12-05-design-pipeline]])
- 2026-12-03: **CI is the merge gate for the project rules.** Every PR runs the tests (incl. the
  brain check and a leftover scan) and a PR-description check for the ponytail and cleanup lines;
  judgment calls such as "is this code dead" stay with the threads. A red check is a warning,
  not a lock (a free private repo gets no branch rules), so nobody merges on red
  ([[2026-12-03-ci-merge-gate]])
- 2026-12-03: **Dated logs are history and stay as written; pages about the present get
  corrected** when a decision changes ([[2026-12-03-cleanup-dead-code]])
- 2026-12-03: **Proof scripts are locked by the network, not by Python.** `run_python` scripts run
  in their own `prover` container whose only network holds a scope-checking proxy; the in-Python
  guard is deleted, and `proof` no longer waits for my `y`, so the M8 loop can run unattended
  ([[2026-12-03-run-python-network-lock]])
- 2026-12-03: **Training data is picked by the proof, not by hand.** A run becomes a training
  example only if its scoreboard proof lists a newly solved challenge; the old `GOOD` marker is
  gone, and flagged findings never count. Rows use the Hugging Face chat format with tool calls,
  so any model's own template renders them ([[2026-12-03-m8-training-data-plumbing]])

- 2026-12-03: **M6 tools built without hardware:** a cookie-keeping `browse`, `find_paths`,
  `check_scoreboard` and a `run_python` proof tool (its first in-Python guard was replaced the
  same day by the network lock above); ZAP and a headless browser left out until runs show the
  need ([[2026-12-03-agent-tool-layer]])
- 2026-12-03: **Tools come in loadouts per purpose:** `loadouts/<name>.yaml` lists the tools the
  agent carries for one job; deleting a line removes a tool. The scope guard still decides what
  each tool may touch ([[2026-12-03-agent-tool-layer]])
- 2026-12-03: **MCP servers plug into the bag:** list `mcp:<server>/<tool>` in a loadout; the
  server runs in the sandbox and every call asks me first ([[2026-12-03-agent-tool-layer]])
- 2026-12-03: **The mockup now covers a whole run, not only building the agent:** a Run window
  with a kill switch and permission prompts, a Report window (proof, steps, fix, rerun to check
  the fix), a History window comparing model versions, and a read-only scope fence with an
  "I own this" check for new drop-ins ([[2026-12-02-agent-lab-hud-redesign]])
- 2026-12-02: **New design baseline: the sandbox is the whole screen**, everything else is in a
  left slide-out menu of draggable windows (Character, Bag, Forge, Socket, Transcript, Metrics,
  Train, Comms). The agent is a thinking orb, menu icons are hairline drawings. Saved in
  `docs/design/agent-lab-hud.html` ([[2026-12-02-agent-lab-hud-redesign]])
- 2026-12-02: **Six gear slots are not a tool limit.** Each slot holds several tools; a tool
  budget sized to the model caps the total, because small models get confused by many tools
  ([[2026-12-02-agent-lab-hud-redesign]])
- 2026-12-02: **A drop-in appears in the arena only once it's plugged in, and each carries a win
  check** I can type myself for my own drop-ins ([[2026-12-02-agent-lab-hud-redesign]])
- 2026-11-30: **The drop-in is a general socket** for any environment (target, repo, website,
  dataset, database, API, game, another agent), each carrying its own win-condition; **tools come
  from three sources**: built-in, custom and MCP connectors ([[product-vision]], [[2026-11-30-juice-shop-baseline-run]])
- 2026-11-30: **A slow tool returns partial results instead of blocking the run** (nuclei capped
  at 180 s), and `port_scan` accepts `host:port` ([[2026-11-30-juice-shop-baseline-run]])
- 2026-11-30: **Only the scoreboard proves a breach.** The report lists Juice Shop challenges
  newly solved during the run (breach categories, difficulty 2+); the model's summary and
  findings are marked unverified and `<think>` notes are stripped ([[2026-11-30-juice-shop-baseline-run]])
- 2026-11-30: **The interface's look is picked: the v4 blueprint palette** (look dropped 2026-12-05, see above), with tools equipped
  into named slots like game gear (the first layout was replaced by the 2026-12-02 baseline). The
  interface stays general-purpose, and the agent-first route is reaffirmed unchanged
  ([[2026-11-30-agent-lab-ui-mockup]])
- 2026-11-29: **The plumbing is proven on the laptop.** The laptop runs `qwen3:0.6b` (kept in
  its local `model.yaml`, not committed) because 1.7b made it lag; the audit log, not the
  model's summary, is the record of what happened
  ([[2026-11-29-laptop-sandbox-proven]])

- 2026-11-29: **One file picks the model.** `model.yaml` (next to `scope.yaml`) sets the model,
  server and context size; `scripts/check_hardware.py` suggests a size for the machine and can
  write it in. Swapping a model is a one-line edit. The laptop proves the plumbing with
  `qwen3:1.7b` now; the HOME PC swaps in a bigger one later
  ([[2026-11-29-model-swap-and-hardware-check]])

- 2026-11-28: **The product vision is the north star.** The end product is a visual agent lab
  with eight capabilities (pick a model, visual sandbox, tool library, custom tools, training,
  hands-on weights, drop-in targets, instructions). General-purpose, security first. Training
  (5) and weight tuning (6) come last, matching the agent-first route
  ([[2026-11-28-capture-product-vision]])

- 2026-11-28: **Agent first, training second.** Route: open-weight model → real attack tools
  and scaffolding in the sandbox (no training needed) → the [[expert-iteration]] loop (M8) as the
  engine → fine-tune only on kept proven-breach transcripts. Training data is the loop's output,
  not an input; ready datasets are optional warm-up. RL from the win-checker comes later
  ([[2026-11-28-agent-first-training-route]])

- 2026-11-27: The main source of training data is the lab's own winning runs (the M8 breach
  gym loop on [[data-sources]]); ready datasets are reference and warm-up only
  ([[2026-11-27-set-up-second-brain]])
- 2026-11-27: Four Kaggle datasets judged: two `reference`, two `reject`. None fits training,
  because none records proven attacks on web apps ([[datasets]])
- 2026-11-27: Every dataset gets a card and a verdict in [[datasets]]; raw data stays in
  `training/data/raw/`. First card: the Kaggle attack dataset, verdict `reference`
  ([[2026-11-27-set-up-second-brain]])
- 2026-11-27: The roadmap moved into the brain as [[roadmap]], so the plan updates with the work
  ([[2026-11-27-set-up-second-brain]])
- 2026-11-27: Second brain lives in `brain/` inside the lab repo, browsed in Obsidian, rules
  in [[CONVENTIONS]] ([[2026-11-27-set-up-second-brain]])
- 2026-11-26 (changed 2026-12-08, see above): Open-weight model trained on my own HOME PC, not a paid API: free, and I have time
- 2026-11-26: Every action goes through a scope guard on an internet-less network

## How I work on it

- [[working-preferences]]: planning, cost, success criteria and explanation style

## Data

- [[datasets]]: every dataset judged, with its verdict
- [[data-sources]]: where to find more, and the loop that makes training data

## How it's built

- [[ai-security-lab-architecture]]: the parts, the diagram and the safety boundaries

## Ideas the project is built on

- [[defense-in-depth]]: how the lab keeps itself safe
- [[inversion]]: the lab attacks my projects so I can fix them first

## Open questions

- Which capable brain to use, now that Claude's API is ruled out for offensive work (a non-Claude
  hosted model whose terms permit security testing, a rented cloud GPU with a bigger open model, or
  local fine-tuning), and what a run costs ([[2026-12-12-first-breach-attempt]])
- Parked with the local path: how far a small trained model gets at breaching, and whether colibri
  can run a big model fast enough on my AMD card ([[2026-12-07-small-model-strategy]])
- What a drop-in package looks like: the environment, its scope entries and its win-checker in one
  place, so plugging in a repo or a dataset is as easy as Juice Shop
- Which other vertical to try second once security works, to prove the lab is general-purpose
- How to make the win-checker trustworthy enough that it can't be fooled, before RL is tried
- Which of my projects to test first (the pilot)
- How many tools each model really handles (the tool budget). The win check's format for my own
  apps is settled: secret markers ([[2026-12-08-breach-referee]])
- How to prove a breach that changes something (a changed password, a deleted row), which secret
  markers can't see: likely a referee request before and after the run, like the scoreboard
- Which practice apps to add to the sandbox after Juice Shop and DVWA (WebGoat and crAPI are
  the first candidates on [[data-sources]])

## Logs

- [[2026-12-14-breach-replay]]
- [[2026-12-13-colibri-first-local-breach]]
- [[2026-12-12-first-breach-attempt]]
- [[2026-12-11-pre-public-audit]]
- [[2026-12-08-capable-brain-pivot]]
- [[2026-12-08-hosted-models]]
- [[2026-12-08-breach-referee]]
- [[2026-12-08-window-unfold]]
- [[2026-12-08-menu-bottom-no-top-bar]]
- [[2026-12-08-induction-button]]
- [[2026-12-07-home-pc-poc-run]]
- [[2026-12-07-cpu-setup-guide]]
- [[2026-12-07-home-pc-rename]]
- [[2026-12-07-small-model-strategy]]
- [[2026-12-07-cpu-training]]
- [[2026-12-07-keep-going]]
- [[2026-12-07-sandbox-window]]
- [[2026-12-07-saved-bags]]
- [[2026-12-07-socket-scope-command]]
- [[2026-12-07-real-model-list]]
- [[2026-12-07-forge-own-tools]]
- [[2026-12-07-metrics-and-instructions]]
- [[2026-12-07-menu-ring-and-bag-cards]]
- [[2026-12-06-whats-left]]
- [[2026-12-06-train-window]]
- [[2026-12-06-history-window]]
- [[2026-12-06-connect-screen-to-lab]]
- [[2026-12-06-spotlight-window-frames]]
- [[2026-12-05-socket-run-report-windows]]
- [[2026-12-05-first-hud-interface]]
- [[2026-12-05-design-pipeline]]
- [[2026-12-03-ci-merge-gate]]
- [[2026-12-03-cleanup-dead-code]]
- [[2026-12-03-run-python-network-lock]]
- [[2026-12-03-m8-training-data-plumbing]]
- [[2026-12-03-agent-tool-layer]]
- [[2026-12-02-agent-lab-hud-redesign]]
- [[2026-11-30-juice-shop-baseline-run]]
- [[2026-11-30-agent-lab-ui-mockup]]
- [[2026-11-29-laptop-sandbox-proven]]
- [[2026-11-29-model-swap-and-hardware-check]]
- [[2026-11-28-capture-product-vision]]
- [[2026-11-28-agent-first-training-route]]
- [[2026-11-27-set-up-second-brain]]
