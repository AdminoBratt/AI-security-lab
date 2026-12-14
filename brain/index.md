---
title: Brain index
type: map
tags: [note, knowledge-management]
created: 2026-11-27
updated: 2026-12-10
status: growing
---

# Brain index

Start here. This is the map of everything in the second brain. The rules for writing pages
are in [[CONVENTIONS]]; read them before adding anything.

## The system I'm building

- [[ai-security-lab-project]]: **project hub**: status, decisions, open questions. Start here
- [[product-vision]]: **north star**: the visual agent lab we're building toward, and where each part sits
- [[working-preferences]]: how I like to work; every Claude session loads it
- [[data-sources]]: where to find good data, and the loop that makes training data in the lab
- [[datasets]]: every dataset evaluated for training or testing, with its verdict
- [[roadmap]]: the plan, milestone by milestone, with live status
- [[ai-security-lab-architecture]]: the main parts and how they fit together, with a diagram
- [[ai-security-lab]]: what the AI security lab is, how its parts fit, and where to read more
- [[tradeoffs]]: five trade-offs weighed while building the lab, and the decision on each

## Maps by domain

- [[security]]: attack, defense and hardening ideas
- [[psychology]]: how minds work and fail, including attackers' and defenders'

## Domain tags in use

Add a tag here in the same change that first uses it (see [[CONVENTIONS]], section 2).

- `psychology`
- `economics`
- `leadership`
- `security`
- `ai`
- `software-engineering`
- `knowledge-management`

## Recent logs

- [[2026-12-14-breach-replay]]: the Transcript replays a saved run in seconds, for a repeatable README GIF
- [[2026-12-13-colibri-first-local-breach]]: colibri streams a 35B MoE on the AMD GPU; first FREE local proven breach (Login Admin + Password Strength) - the model wall is down
- [[2026-12-12-first-breach-attempt]]: engine proven end to end, but Claude's API refuses offensive work and qwen3:4b is too weak/slow; the brain is the wall
- [[2026-12-11-pre-public-audit]]: repo checked before going public, no secrets found, authorized-use note added
- [[2026-12-08-menu-bottom-no-top-bar]]: Menu button at the bottom centre, top bar removed
- [[2026-12-08-capable-brain-pivot]]: local training parked; a capable hosted brain plus my own app's referee is the path, and the rig is complete
- [[2026-12-08-hosted-models]]: a hosted model (e.g. Claude) picked from the Character window, through a gateway
- [[2026-12-08-breach-referee]]: a referee of secret markers proves breaches on my own apps
- [[2026-12-08-window-unfold]]: windows unfold from their centre, replacing the Tooltip pick
- [[2026-12-08-induction-button]]: Start and Stop get my Induction Button pick
- [[2026-12-07-home-pc-poc-run]]: first PoC run on the HOME PC; run to trained adapter works, Ollama needs GGUF
- [[2026-12-07-cpu-setup-guide]]: the home PC setup guide runs everything on the CPU, no NVIDIA steps
- [[2026-12-07-home-pc-rename]]: the GPU PC is now called the HOME PC; its GPU isn't used
- [[2026-12-07-small-model-strategy]]: find the small model's ceiling first; the PoC proves the software, not the model
- [[2026-12-07-cpu-training]]: fine-tuning runs on the CPU, so any PC can do the proof of concept
- [[2026-12-07-keep-going]]: the agent is sent back to work when it quits before proving a breach
- [[2026-12-07-sandbox-window]]: the Sandbox window shows who can talk to whom
- [[2026-12-07-saved-bags]]: the Bag saves and equips bags of tools from the screen
- [[2026-12-07-socket-scope-command]]: the Socket puts my own project in scope, no commands
- [[2026-12-07-real-model-list]]: the Character lists the models really downloaded
- [[2026-12-07-forge-own-tools]]: own tools as small files; the Forge window makes them
- [[2026-12-07-metrics-and-instructions]]: Metrics window shows benchmark recall over time; the Run window takes typed instructions
- [[2026-12-07-menu-ring-and-bag-cards]]: the menu becomes a ring and the Bag becomes cards, from my 21st picks
- [[2026-12-06-whats-left]]: session wrap-up and what's left until the end product, backend and frontend
- [[2026-12-06-train-window]]: Train window walks through the expert-iteration loop; fine-tuning needs an NVIDIA card, the HOME PC has AMD
- [[2026-12-06-history-window]]: History and Transcript windows: past runs, proven breaches per model, training data, and each step of a run
- [[2026-12-06-connect-screen-to-lab]]: the screen starts real agent runs through a bridge in the sandbox, with no new network port
- [[2026-12-06-spotlight-window-frames]]: windows get the Spotlight Card glow; the navigation bar and three more picks wait for fetches
- [[2026-12-05-socket-run-report-windows]]: Socket, Run and Report windows; drop-in orb beside the agent; sample run with an ask-first card
- [[2026-12-05-first-hud-interface]]: first real interface: arena, menu, draggable Character and Bag windows in the arcane look, sample data
- [[2026-12-05-design-pipeline]]: new design pipeline (21st.dev, Hallmark, Astryx, hairline, unslop); the mockup keeps only its layout
- [[2026-12-03-ci-merge-gate]]: every PR now gets an automatic check that blocks merge when tests, brain, PR description or leftover rules fail
- [[2026-12-03-cleanup-dead-code]]: removed a dead shim script and corrected status lines that still described replaced decisions
- [[2026-12-03-run-python-network-lock]]: proof scripts run in their own container that can only reach a scope proxy; no more yes per script
- [[2026-12-03-m8-training-data-plumbing]]: M8 plumbing: only proven-breach runs become a training file in chat-with-tools format
- [[2026-12-03-agent-tool-layer]]: M6 tools: browser session, hidden-path finder, scoreboard check and an approved Python proof tool
- [[2026-12-02-agent-lab-hud-redesign]]: the interface redesigned as a full-screen sandbox with a slide-out menu; new design baseline
- [[2026-11-30-juice-shop-baseline-run]]: M3 laptop run hit (0 proven breaches); two tool bugs fixed; the drop-in socket and MCP tool sources added to the vision
- [[2026-11-30-agent-lab-ui-mockup]]: the first look of the agent lab interface designed; v4 blueprint picked
- [[2026-11-29-laptop-sandbox-proven]]: the empty sandbox and a tiny model proven on the laptop, one agent run end to end
- [[2026-11-29-model-swap-and-hardware-check]]: one file picks the model, a hardware check suggests the size, laptop setup guide
- [[2026-11-28-capture-product-vision]]: the end product written down: a general-purpose visual agent lab, security first
- [[2026-11-28-agent-first-training-route]]: the training route locked in: tools first, data from the loop

- [[2026-11-27-set-up-second-brain]]: the brain built, the roadmap moved in, the data plan made

## Pages to write

Links here may point to pages that don't exist yet. Remove a line once its page is written.

- [[threat-modeling]]: STRIDE and friends, for planning attacks on a target
- [[canary-token]]: a planted secret whose appearance proves someone got where they shouldn't (the breach referee)
