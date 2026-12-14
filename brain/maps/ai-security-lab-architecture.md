---
title: AI security lab architecture
type: map
tags: [note, security, ai]
aliases: [architecture, system design, how the lab fits together]
created: 2026-11-27
updated: 2026-12-08
status: growing
---

# AI security lab architecture

The mental model of the whole system: its main parts, what each one is responsible for, and
how they fit together. It is kept current automatically: any change that adds, removes or
rewires a part updates this page in the same commit (rule in the repo's `CLAUDE.md`). For
status and decisions see [[ai-security-lab-project]]; for the plain-words intro see
[[ai-security-lab]].

## The picture

```mermaid
flowchart LR
  you([You]) -->|python -m agent| agent
  you -->|npm run dev| ui["Interface<br/>ui/"]
  ui <-->|files in runs/ui/, no network port| bridge
  subgraph sandbox["Sandbox: 'lab' network, no internet"]
    bridge["UI bridge<br/>agent/ui_bridge.py"] -->|python -m agent| agent
    agent["Agent loop<br/>agent/"] <-->|asks / answers| model["Model server<br/>Ollama"]
    modelcfg[("model.yaml<br/>which model")] -.-> agent
    agent <-->|hosted model picked| gateway["Model gateway<br/>agent/model_gateway.py"]
    agent --> guard{"Scope guard<br/>scope.yaml + scope.d/"}
    guard -->|allowed| tools["Attack tools<br/>toolbox/"]
    guard -.->|refused| agent
    tools --> targets["Targets<br/>practice apps + your projects"]
    tools --> agent
    tools -->|proof script| prover
  end
  subgraph proofnet["'proof' network: prover + proxy only"]
    prover["Prover<br/>runs Python proofs"] --> pproxy{"Scope proxy<br/>agent/proof_proxy.py"}
  end
  pproxy -->|in scope only| targets
  gateway -->|https to a saved endpoint, or http to a local model server on the host; adds the key| hostedapi(["Hosted model<br/>Claude's API, or local colibri on the host"])
  referee[("Referee<br/>referees/ + agent/referee.py")] -.->|secret markers, never shown to the model| agent
  agent --> audit[("Audit log<br/>runs/")]
  agent --> reports[("Reports<br/>reports/")]
  reports --> evalbox["Benchmark<br/>eval/"]
  audit --> training["Training<br/>training/"]
  training -->|better model| model
  hwcheck["Hardware check<br/>scripts/check_hardware.py"] -. suggests a size .-> modelcfg
  ci["CI scanners + merge gate<br/>.github/workflows/"] -. checks every push and PR .-> code[("Your code")]
  brain["Second brain<br/>brain/ + CLAUDE.md"] -. context for every Claude session .-> you
```

Think of it as a sealed practice room. The **agent** is the tester, the **model** is its
brain, the **scope guard** is the guard at the door checking every request against a list,
and the **network** is the room's walls. Everything the tester does is written down
(**audit log**), graded (**benchmark**) and used to teach it (**training**).

## The parts

| Part | Where | Job | Talks to |
| --- | --- | --- | --- |
| Sandbox network | `docker-compose.yml` | Internal `lab` network with no route to the internet: the first lock | Everything inside it |
| Model server | `ollama` service | Runs the open-weight model (on the HOME PC), answers the agent | Agent; `egress` network only to download models |
| Model settings | `model.yaml`, `agent/model_config.py` | The one place that picks the model, its server (`ollama` or `openai`-style) and context size; flags and `LLM_*` env vars override it for one run | Agent loop |
| Model gateway | `model-gateway` service, `agent/model_gateway.py`, `hosted_models.json` (gitignored) | The agent's one door to a hosted model (Claude's API or any OpenAI-compatible endpoint). Forwards only chat requests, only to the endpoints I saved in the Character window - over https, or over http to a local model server on this machine (`localhost`/`host.docker.internal`, e.g. colibri serving a big model on the host GPU) - and adds the API key itself, so the key never passes through the agent. No key saved = a clear "add your key" answer | Agent (on `lab`), hosted model (on `egress`) |
| Hardware check | `scripts/check_hardware.py` | Reads RAM, CPU and GPU/VRAM and suggests a model that fits; `--write` puts it in `model.yaml` | Me, `model.yaml` |
| Agent loop | `agent/agent.py`, `agent/llm.py` | Think → call a tool → read result → repeat, until done or `max_agent_steps` | Model, tool runner |
| Scope guard | `agent/scope.py`, `scope.yaml`, `scope.d/` | The second lock: every tool call is checked against the list of what I own; risky test kinds wait for my `y` | Tool runner |
| Tool runner and tools | `agent/tools.py`, `toolbox/` | Runs http requests and a cookie-keeping browse session, port scans, nuclei, a hidden-path finder, sqlmap, semgrep and a scoreboard check inside the toolbox container, with rate limits | Targets |
| Loadouts and MCP plug | `loadouts/*.yaml`, `--loadout`, `agent/mcp.py` | The agent's bag of tools for one job (e.g. web breach, code review); delete a line to take a tool out. Without one it carries every built-in tool. The Bag window can equip a saved bag and save what's equipped as a new file. A bag can name forged tools too: my own tool as one Python file in `loadouts/forged/` (made in the Forge window or by hand), whose script runs in the prover like `run_python`, so the same network lock holds. A bag can also borrow tools from an MCP server started inside the sandbox; each such call asks me first. Only decides what the agent sees, never what it may touch | Tool runner |
| Proof sandbox | `prover` and `proof-proxy` services, `agent/prover.py`, `agent/proof_proxy.py` | Runs the model's Python proof scripts in their own container, handed over through the `proof-queue` volume. That container sits alone on the internal `proof` network with the scope proxy, which forwards a request only if `scope.yaml` allows it. No `y` needed; keeps each script in `runs/<run-id>/proofs/` | Targets, through the proxy |
| Breach referee | `agent/referee.py`, `referees/`, `--referee` | The win check for my own apps, which have no scoreboard. A referee file lists wins, each with a secret marker I plant in the running app where a stranger must never reach. A win is proven only when its marker first appears in what a target-facing tool got back from the app (not in anything the model wrote or was told, not from reading code or an MCP tool). The Socket window's **Make one** button makes a marker for my own drop-in and the bridge writes it to `runs/ui/referee.yaml`. `referees/*.yaml` stay local; only `referees/example.yaml` is shared | Agent run, audit log |
| Audit log | `agent/audit.py` → `runs/<run-id>/` | Records every model message and tool call; saves the transcript, the tool list the model saw, and the win check's proof (the scoreboard, or the referee) | Training (only runs with a proof become examples) |
| Targets | `juice-shop`, `dvwa`, `targets/`, `code/` | Practice apps, plus copies of my own projects added with `scripts/add_target.py` | Attacked by tools |
| Reports | `reports/` | Proven breaches (what the win check proved: challenges newly solved on the Juice Shop scoreboard, or my app's referee wins), then the model's unverified summary and findings | Me, benchmark |
| Benchmark | `eval/` | Scores a run against known bugs, so training is measured | Reports |
| Training | `training/` | Keeps only proven-breach runs, writes them as chat rows with tool calls, and fine-tunes a LoRA adapter: `train_cpu.py` on any CPU, `train_qlora.py` on an NVIDIA GPU | Produces an adapter, a merged model folder or a GGUF for Ollama |
| CI scanners + merge gate | `.github/workflows/` | Free scans (gitleaks, semgrep, trivy) and tests on every push; on every PR, also checks the description has the ponytail and cleanup lines. Tests include the brain check and a leftover scan (stray to-do markers, malformed `shortcut:` comments). Red checks would lock the merge button only with a branch rule, which a free private repo doesn't get | GitHub |
| Interface | `ui/` | The screen (M7): arena, circular menu, draggable game windows (Character, Bag, Forge, Socket, Run, Report, History, Transcript, Train, Metrics, Sandbox). React app built through `docs/DESIGN_PIPELINE.md`. Its dev server (`npm run dev`, `ui/vite.config.ts`) passes Start, approval answers and Stop to the UI bridge and reads back the run's audit events and report. The Forge writes forged tools into `loadouts/forged/`. History, Transcript (which can also replay a saved run step by step, for recordings), Train and Metrics read past and running runs straight from `runs/`, `reports/`, `training/data/` and `eval/history.csv` (no bridge needed). With no bridge running (or as a static preview) it shows sample data and a scripted sample run | Me in the browser, UI bridge |
| UI bridge | `agent/ui_bridge.py`, `runs/ui/` | Runs inside the toolbox. Swaps small files with the screen through the shared repo folder (no network port), reports the models the model server has (read once at start), starts (for a hosted model, pointed at the model gateway) an ordinary `python -m agent` run with only known built-in or forged tools, turns its approval questions into the screen's Allow/Deny card, and kills it on Stop and, after I typed "I own this" on a project in the Socket, runs `scripts/add_target.py --url` for it (that script's checks still apply, e.g. no public IPs) | Interface, agent loop |
| Second brain | `brain/`, `CLAUDE.md`, `.claude/commands/` | Knowledge and project memory, so every Claude session starts with the full picture | Claude sessions, me in Obsidian |

## Boundaries that matter

- **Two independent locks** ([[defense-in-depth]]): the network blocks the internet even if
  the scope guard has a bug, and the scope guard blocks out-of-scope targets *inside* the
  network. Never weaken either. Python proof scripts are fenced by the network too: they run in
  the `prover`, which can reach only the scope proxy, so no trick inside Python gets out.
  `scripts/check_isolation.py` checks that.
- **A hosted model is a third party.** Picking one sends what the agent sees (pages, findings,
  my app's answers) to that provider. The agent still has no internet: only the model gateway
  reaches out, only to the endpoints in `hosted_models.json`, and only it holds the key.
- **Target content is data, not instructions.** Pages and code the agent reads can try to trick
  the model, which is why the locks live outside the model.
- **The model never grades its own homework.** Only the win check decides a breach: the Juice Shop
  scoreboard, or my app's referee, whose secret markers never reach the model and count only when
  the app itself hands them over.
- **Private stays local.** `runs/`, `reports/`, `code/`, `scope.d/*.yaml`, `targets/*.compose.yml`, `referees/*.yaml`,
  training outputs and `brain/sources/raw/` are gitignored.
- **The interface never goes around the locks.** The screen starts runs through the UI bridge,
  which runs the same `python -m agent` as the command line, so the scope guard checks every
  step. They talk through files in the shared repo folder, so the sandbox gets no new network
  port. The screen can widen the scope only for a running project I typed "I own this" for, and only
  through `scripts/add_target.py` in the bridge, the same path as the command line; it can only pick built-in or forged tools
  (no MCP servers; a forged tool's script runs only in the locked prover), and its dev server refuses button presses from other websites.
- **Heavy work on the HOME PC.** The model and training never run in cloud sessions. A tiny model
  can run on the laptop to prove the plumbing (`docs/LAPTOP_SETUP.md`); the hardware check sizes it.

## How one run flows

1. I start `python -m agent` in the toolbox container, or press Start on the screen (the UI bridge
   runs the same command). It reads `model.yaml` to know which model to ask; a hosted model picked on
   the screen is asked through the model gateway instead.
2. The agent sends the scope and the goal to the model.
3. The model asks for a tool; the scope guard checks it; the tool runs; the result goes back. If the
   model stops while the win check shows nothing proven, it is sent back to work (3 times at most).
4. The win check decides what is proven. On Juice Shop the agent reads the scoreboard before and after
   (through the scope guard); only newly solved breach challenges count. On my own app (`--referee`,
   or a marker set in the Socket) only the referee's markers that came back from the app count. The report goes to `reports/`, every step to `runs/`.
5. `eval/score.py` grades the run. `training/prepare_dataset.py` turns only the runs with a win-check
   proof into `training/data/*.jsonl`, which `training/train_cpu.py` (any PC) or
   `training/train_qlora.py` (NVIDIA GPU) trains on.

## Logs

- [[2026-12-08-hosted-models]]: a hosted model (e.g. Claude) picked from the Character window, through a gateway
- [[2026-12-08-breach-referee]]: a referee of secret markers proves breaches on my own apps
- [[2026-12-07-keep-going]]: a model that quits early is sent back to work
- [[2026-12-07-sandbox-window]]: the screen draws the networks from the compose files
- [[2026-12-07-saved-bags]]: the Bag saves and equips bags from the screen
- [[2026-12-07-socket-scope-command]]: the Socket puts my own project in scope, no commands
- [[2026-12-07-real-model-list]]: the Character lists the models really downloaded
- [[2026-12-07-forge-own-tools]]: own tools as small files, made in the Forge window
- [[2026-12-07-metrics-and-instructions]]: Metrics window and typed instructions for a run
- [[2026-12-07-menu-ring-and-bag-cards]]: menu ring and Bag cards from my picks
- [[2026-12-06-train-window]]: Train window shows the expert-iteration steps and the training set
- [[2026-12-06-history-window]]: History window reads past runs from `runs/`
- [[2026-12-06-connect-screen-to-lab]]: UI bridge added, the screen starts real runs
- [[2026-12-05-socket-run-report-windows]]: Socket, Run and Report windows, still sample data
- [[2026-12-05-first-hud-interface]]: interface added (`ui/`), not wired yet
- [[2026-11-30-juice-shop-baseline-run]]: scoreboard proof added to the report
- [[2026-11-29-model-swap-and-hardware-check]]: model settings and hardware check added
- [[2026-11-27-set-up-second-brain]]: page created
