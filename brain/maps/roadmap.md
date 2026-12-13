---
title: Roadmap
type: map
tags: [note, security, ai]
aliases: [plan, milestones, roadmap ai security tester]
created: 2026-11-27
updated: 2026-12-12
status: growing
---

# Roadmap

The plan for the AI security tester, worked backward from the end state, with the live status
of every milestone. This page is the single source of truth for the plan: the project hub
([[ai-security-lab-project]]) links here instead of repeating it. Moved into the brain on
2026-11-27 from the original roadmap doc.

**North star: [[product-vision]].** The end product is a visual agent lab where you pick a
model, put it in a sandbox, give it tools (ready-made or your own), train it, tune its weights,
drop in targets and give it instructions. Security is the first use, not the only one. Every
milestone below serves one of that page's eight capabilities; this page is the order and the how.

## TL;DR

**Chosen path (changed 2026-12-08): a capable brain in my own sandbox.** For a result I can trust on my own apps, a capable hosted model (paid per use with my own key) drives real security tools inside the sealed sandbox. The fully free, local path (an open-weight model run and fine-tuned on my own PC) stays as a working proof of concept for anyone with better hardware; its training is parked ([[2026-12-08-capable-brain-pivot]]).

**Correction (2026-12-12): the capable brain cannot be Claude's API.** The first live attempts proved Claude's safety layer refuses offensive-security prompts (empty, `content_filter`) against a recognizable vulnerable app, even with honest authorized-test framing - and we will not jailbreak around it. The hosted brain must be a provider/model whose terms permit authorized security testing. The local `qwen3:4b` has no such filter but is too weak and too slow on the HOME PC's CPU to breach Juice Shop (looped on the wrong endpoint; 8-15 min/step until the 900s timeout crashed it). The engine, tools, approval gate, sandbox and scoreboard referee are all proven working - the model is the only wall ([[2026-12-12-first-breach-attempt]]).

**Breakthrough (2026-12-13): the free local path works - colibri is the HOME PC brain.** The [colibri](https://github.com/JustVugg/colibri) inference engine streams a 35B MoE (Qwen3.6-35B-A3B) from disk on the AMD RX 5700 via Vulkan, sidestepping the 8 GB-VRAM / 16 GB-RAM ceiling that OOM-killed qwen3:8b and left only the too-weak qwen3:4b. Through the sandbox it **proved 2 real breaches on Juice Shop's scoreboard** (`Login Admin`, `Password Strength`) at ~6 tok/s, ~31 min for a 13-step run - where qwen3:4b proved 0 and timed out. So the "model is the wall" correction below is resolved for free: no paid API needed for the baseline. Wiring is a config swap (colibri as a hosted endpoint the gateway reaches on the host) ([[2026-12-13-colibri-first-local-breach]]).

**The lab is built and on GitHub:** [AdminoBratt/AI-security-lab](https://github.com/AdminoBratt/AI-security-lab). Milestones M0 to M6 and the M8 plumbing are coded and tested in the cloud. The next real step is on your HOME PC: start the sandbox, download a model, and record the first baseline score.

**The goal is to breach a running system** the way a real attacker would (bypass login, reach another user's data, chain small flaws into a full compromise), not to flag every minor code smell. The benchmark scores proven breaches, and training rewards attempts that actually broke in.

**It attacks any project you own, not a fixed list.** One command (`scripts/add_target.py`) drops a project into the sandbox and adds it to scope.

**The route is agent first, training second** (decided 2026-11-28, see the strategy section below). The order: (1) sandbox and scanners [built], (2) agent on an untrained model [built], (3) baseline score, (4) give the agent real attack tools and a better think-act structure, then score again, (5) the expert-iteration loop: run, keep only proven breaches, fine-tune on them, repeat. Ready-made datasets are an optional warm-up, and the dashboard comes after the loop works.

One honest caveat: an 8B to 32B model you tune at home is weaker than the top hosted models at long multi-step reasoning. Strong tooling, narrow training tasks, a good benchmark and the gym approach close much of that gap.

## Strategy: agent first, training data comes out of the loop

Decided 2026-11-28 ([[2026-11-28-agent-first-training-route]]). This is the order every session
follows. If a task doesn't fit it, check here before starting.

**The big idea: training data isn't something we feed in up front. It's what the agent produces
when it runs well.** Think of an apprentice locksmith: you don't hand them a textbook first. You
give them good tools and practice locks, let them try, and keep a notebook of every lock they
actually opened and how. That notebook is the training material.

### A capable brain for my own apps; local training parked

Decided 2026-12-08 ([[2026-12-08-capable-brain-pivot]]). My hardware can't run or train a model strong
enough to give a verdict I'd trust, so the local train-and-fine-tune path is **parked**. For my own
use, a capable hosted model (any OpenAI-compatible endpoint; **not Claude's API** - it refuses
offensive prompts, see the 2026-12-12 correction above) is picked in the Character window and hunts
for holes where a stranger's input meets my app:
sign-up, login, payments, file uploads, admin pages. A secret-marker referee proves the breach. The
rig is complete; what's left is horsepower (an API key, or better hardware / a rented GPU), not
software. A clean pass means "nothing this agent knew to try got through": confidence, not a
guarantee. The section below and the training milestones stay valid for the local proof of concept.

### Small model first, proof of concept first (parked 2026-12-08)

Decided 2026-12-07 ([[2026-12-07-small-model-strategy]]). Train a **small** model to be as good as
possible at one thing, breaching systems, and find out how far it gets. Only then pick the next
lever: a bigger model, a different model, more training and data, or deeper weight changes. Before
any serious training, a **proof of concept** shows the software chain works end to end on ordinary
hardware: breach run, keep the proven runs, train a LoRA adapter on the CPU with a tiny model and
dataset, export it, load it back and run it. The PoC proves the software, not the model; a rented
cloud GPU is only for training seriously afterwards.

### The route, in priority order

1. **Model.** An open-weight base model (free to download, runs on the HOME PC). It already knows
   a lot about security out of the box.
2. **Tools and sandbox first.** Give the agent real attack tools (nmap, an intercepting proxy
   like ZAP, sqlmap, a shell, a browser) against a target in the sandbox. This is the biggest
   early win and needs no training at all: better tools and a feedback loop matter more than
   more model weights.
3. **Iterate: the expert-iteration loop (M8).** Run the agent at targets, log every attempt,
   and keep **only** the transcripts where the win-checker confirms a proven breach. The
   breach-only win-checker is the filter.
4. **Train on the loop's output.** Fine-tune on the kept proven-breach transcripts. A better
   model makes better transcripts, so the next round has more and harder wins. Repeat. Ready
   datasets (Kaggle and the like) are optional warm-up or reference only.

That's why the **M3 baseline comes first**: it measures the raw model plus tools before any
training, so every later step (better tools, a training round) has to beat a real number.
See [[expert-iteration]] for the idea in general.

### The improvement levers, cheapest first

| Lever | What it means in plain words | Effort | Payoff | When |
| --- | --- | --- | --- | --- |
| Tools | Real attack tools the agent can call: shell, browser, proxy, sqlmap, a Python sandbox for proof scripts | Low | Big | Right after the baseline |
| Scaffolding (prompting) | A fixed work rhythm: recon, then hypothesise, then exploit, then verify; a scratchpad for notes; the agent must state its proof before it may claim a win | Low | Big | With the tools |
| Retrieval (RAG) | Let the agent look things up while it works: Exploit-DB, the brain's wiki, past winning transcripts. Like an open-book exam | Low to medium | Medium to big | With the tools |
| Playbooks | A memory of attack patterns that worked before ("Juice Shop login: try SQL injection in the email field"), fed back in on the next run | Medium | Medium | Once there are a few wins |
| Expert iteration (M8) | Run many times, keep only proven breaches, fine-tune on them, repeat | Medium | Big, and it compounds | **The core plan**, once the tools are in |
| Reinforcement learning (RL) | Train directly on the win-checker's yes/no as a reward signal (GRPO/PPO) | High | Big, but risky | Later, only once the win-checker is trustworthy and expert iteration stops improving |

The first four need no training, so do them before spending GPU hours on fine-tuning. RL waits
because a sloppy win-checker teaches the model to fake wins instead of breaking in.

### Order of work, mapped to the milestones

The milestone numbers stay the same (code and docs refer to them), but they run in this order:

1. **M3** baseline: raw model plus today's tools. ← current focus
2. **M6, tools half** (pulled forward): shell, browser, proxy, a Python sandbox for proofs; plus
   the scaffolding, retrieval and playbook levers. Score again on M3.
3. **M8** expert-iteration loop: Juice Shop's scoreboard as the first win-checker, then WebGoat
   and crAPI. This is the engine, not an optional extra.
4. **M5** fine-tune on the kept transcripts (the same QLoRA pipeline), score, keep only if
   better, and go back to step 3.
5. **M6, fix half**, then **M7** interface and scheduling.
6. **M4** public datasets: optional warm-up, whenever it helps. Not a prerequisite.

## Desired end state

This is the end state of the **security vertical**. The wider product it lives inside, the
general-purpose agent lab, is on [[product-vision]].

You register one of your projects (a repo plus a staging URL), press **Run assessment**, and within an hour get a ranked list of real, reproduced weaknesses, each with a proof, a severity, and a ready-to-merge fix. Concretely, the finished system:

- **Knows only your targets.** A scope file lists the repos, domains and IPs you own; anything else is blocked at the network layer, not just by a prompt.
- **Tests from both sides.** White-box: reads source, dependencies, secrets, IaC and container images. Black-box: crawls and attacks a running staging copy the way an outside attacker would (auth bypass, injection, IDOR, SSRF, misconfig).
- **Proves before it reports.** Every finding has a reproduction (request, payload, response) so you aren't drowning in scanner noise.
- **Fixes, not just flags.** Opens a pull request with the patch and a regression test, then re-runs the attack to confirm it's closed.
- **Runs continuously.** Light scans on every PR, a deep agent run nightly or weekly, and a diff of what got better or worse.
- **Defends too.** Suggests hardening (headers, rate limits, WAF rules, logging and alerts) and checks that your detections actually fire when it attacks.
- **Is measurable.** You track true-positive rate, time-to-fix, and how many seeded bugs it catches in a benchmark app.

## The model: which open model for your hardware

**Your GPU memory (VRAM) decides the model size.** QLoRA trains a 4-bit copy of the model plus small adapter weights, so you can tune models far bigger than full fine-tuning would allow. Pick a base model that already does good **tool calling** and **code**, since the agent depends on both.

| Your hardware | Train with QLoRA | Good base models to try | What to expect |
| --- | --- | --- | --- |
| No GPU / CPU only | Not practical | Run small models only (3B to 8B, 4-bit) | Use it for inference; rent a GPU for a few hours to train |
| 8 GB VRAM (RTX 3060 Ti, 4060) | 7B to 8B, short context | Qwen3 8B, Llama 3.1 8B, Foundation-Sec-8B | Fine for triage and code review; weak at long attack chains |
| 12 to 16 GB (RTX 3060 12GB, 4070 Ti, 4080) | up to 14B | Qwen3 14B, Phi-4 14B, gpt-oss-20b | Solid all-rounder for this project |
| 24 GB (RTX 3090, 4090) | up to about 32B | Qwen3 32B, Qwen2.5-Coder 32B, Mistral Small 24B | Best value tier: noticeably better reasoning |
| 48 GB+ (2 x 24 GB, A6000) or Mac with 64 to 128 GB | up to about 70B | Llama 3.3 70B, Qwen 72B class | Closest to hosted-model quality; Mac training via MLX is slower |

Notes on the picks (from general knowledge, check current versions and licenses before downloading):

- **Qwen** models (Apache 2.0) are strong at code and tool calling and are the default recommendation.
- **Foundation-Sec-8B** (Cisco) and **WhiteRabbitNeo** are open models already tuned on security data. They're good starting points or comparison baselines, so you don't start from zero.
- **Llama** models use Meta's community license, which is free for personal use.
- Start small (8B to 14B) even if your GPU is bigger. Training runs are faster, so you learn the pipeline in days, then scale up.

**Rule that keeps this efficient:** never train before you have a benchmark score for the untrained base model. Otherwise you can't tell whether training helped.

## Datasets: what to train on

**The main training data is the output of the M8 loop, not a download** (see the strategy section above). Everything in this section is warm-up or reference material that can top up the loop's own transcripts. Every specific dataset I've evaluated has a card, listed with its verdict on [[datasets]]. Where to find more is on [[data-sources]].

**The most valuable data is task-shaped, not textbook-shaped.** Facts about CVEs are mostly already in the base model; what it lacks is practice doing *your* jobs: "here is code, find the bug", "here is scanner output, which hits are real", "here is a finding, write the patch", "here is a tool result, what's the next tool call".

| Dataset | Teaches | Source type | Use it for |
| --- | --- | --- | --- |
| CVEfixes, BigVul, DiverseVul, PrimeVul | Vulnerable code next to its real fix commit | Public research datasets | Find-the-bug and write-the-fix pairs (PrimeVul has the cleanest labels) |
| NIST Juliet / SARD test suites | Thousands of labeled CWE examples in C, Java, C# | Public (NIST) | Bug-class recognition |
| OWASP cheat sheets, ASVS, CWE, CAPEC, MITRE ATT&CK | Correct defensive guidance and attack taxonomy | Public docs | Q&A pairs and RAG (better as retrieval than training) |
| Sigma rules, Nuclei templates, Semgrep rules | Detection logic and what vulnerable patterns look like | Open-source repos | Defense side: writing detections and rules |
| CTF writeups, HackTricks, PayloadsAllTheThings | Attack reasoning step by step | Public, check each license | Multi-step attack examples |
| **Your own proven-breach transcripts** | Correct tool calls that really broke into Juice Shop, DVWA, crAPI and your staging apps | The M8 loop produces them, filtered by the win-checker | **The main training set**: it teaches your exact tools and format, and only what worked |
| **Your labeled findings** | Real vs false positive, with a reason | Your triage history | Triage accuracy, less noise |
| CyberMetric, CTIBench, SecQA, CyberSecEval | Security knowledge and safety scores | Public benchmarks | **Evaluation only**, never train on them |

How to build the training set:

1. Convert each source into chat-format examples in your base model's template (system, user, assistant, tool messages).
2. Generate more examples with the base model itself, then **keep only ones you verified** (the exploit really worked, the patch really passed the test).
3. Deduplicate, strip any real secrets or personal data, and hold out about 10% for testing.
4. Aim for quality over size: 3,000 to 20,000 clean examples beats 500,000 noisy ones for a LoRA.

## Fine-tuning method

**Use QLoRA with Unsloth (or Axolotl / Hugging Face TRL).** It's free, runs on one consumer GPU, and trains only small adapter weights on top of the frozen base model.

1. **SFT (supervised fine-tuning)** on the proven-breach transcripts from the M8 loop, optionally topped up with warm-up data from above. Typical starting settings: LoRA rank 16 to 64, learning rate around 2e-4, 1 to 3 epochs, sequence length 4k to 8k tokens.
2. **Include tool-call transcripts** in the model's native tool format, so tuning improves tool use instead of breaking it.
3. **Mix in 10 to 20% general instruction data** so the model doesn't forget how to follow ordinary instructions.
4. **Optional preference tuning (DPO)** later: pairs of good vs bad answers from your triage, for example "correctly dismissed false positive" vs "reported noise".
5. **Evaluate after every run** on your benchmark (M3). Keep the adapter only if it beats the previous best.
6. **Merge and quantize**: merge the LoRA into the base, export to GGUF (4- or 5-bit) for llama.cpp / Ollama.

Rough training time (approximate): an 8B QLoRA on 10,000 examples takes a few hours on an RTX 4090 and roughly overnight on an 8 to 12 GB card. A 32B run is several times longer. Expect 5 to 15 runs before you're happy, so start small.

## Local serving

**Serve the tuned model with Ollama or llama.cpp for a single user; switch to vLLM if you want speed or parallel runs.** All three expose an OpenAI-compatible API, so your agent code doesn't care which you use.

- **Ollama**: easiest. Load the GGUF with a Modelfile, tool calling supported for most modern models.
- **llama.cpp server**: most control over quantization and context; runs on GPU, CPU or Mac.
- **vLLM**: fastest on NVIDIA, best for many parallel agent steps; needs more VRAM.
- Keep the model server on the host and expose it to the sandbox on one internal port only, so the sandbox still can't reach the internet.

## Architecture

The full picture, with a diagram and every part's job, is on [[ai-security-lab-architecture]]. In short:

You start a run from the interface. The agent plans using your knowledge base, and every tool call passes the scope guard before it can touch anything. Scanners run inside the sandbox and can reach only allowlisted targets; verified findings come back as a report and fix PRs.

## Milestones, worked backward

### Status

The single source of truth for where each milestone stands. Updated at the end of every work
session (rule in the repo's `CLAUDE.md`).

| Milestone | Status | Next action |
| --- | --- | --- |
| M0 Foundation, scope and local model | Proven on the laptop (2026-11-29): sandbox isolated, `qwen3:0.6b` answers through Ollama, one agent run end to end with the scope guard refusing an out-of-scope target ; Juice Shop reached on the laptop (2026-11-30, [[2026-11-30-juice-shop-baseline-run]]) | Set up the HOME PC |
| M1 Baseline scanners in CI | Built: gitleaks, semgrep, trivy and tests run on every push | Copy `security-scans.yml` into my other projects |
| M2 Agent on the untrained base model | Code built | First full run against Juice Shop on the HOME PC |
| M3 Benchmark before training | Scorer built (`eval/score.py`); report proves breaches with the Juice Shop scoreboard, and on my own apps with a referee of secret markers ([[2026-12-08-breach-referee]]); laptop run done and merged, 0 proven (2026-11-30) | Record the baseline score (about three runs) |
| M4 Warm-up datasets (optional) | Builder built (`training/prepare_dataset.py`); 4 datasets judged, none fit for training | Only if a warm-up helps; not a prerequisite |
| M5 Fine-tune on the loop's wins | Two trainers built: `training/train_cpu.py` runs on any PC's CPU (tested in CI with a tiny model, [[2026-12-07-cpu-training]]) and `training/train_qlora.py` on an NVIDIA GPU; the Train window shows the steps ([[2026-12-06-train-window]]) Proof of concept on the HOME PC's CPU: dataset, training (49 s on `Qwen3-0.6B`) and saving work ([[2026-12-07-home-pc-poc-run]]); **Parked 2026-12-08** ([[2026-12-08-capable-brain-pivot]]): if picked back up, load it into Ollama (needs a GGUF conversion) and run it once; then push that small model as far as it goes before trying a bigger one ([[2026-12-07-small-model-strategy]]); a rented NVIDIA GPU only for serious training; later, a "Save this model" export |
| M6 Attack tools (pulled forward) and fix loop | Tools mostly built: http, nmap, nuclei, sqlmap, code scan, file read, plus (2026-12-03) a browser session, hidden-path finder, scoreboard check and a Python proof tool locked in its own network ([[2026-12-03-run-python-network-lock]]) ([[2026-12-03-agent-tool-layer]]); a model that stops before proving a breach is sent back up to 3 times ([[2026-12-07-keep-going]]); not yet run live | Run them on Juice Shop on the HOME PC and score against M3; then the scaffolding (recon, hypothesise, exploit, verify) and playbooks; ZAP and a headless browser only if runs show the need |
| M7 Interface and scheduling | Design baseline set (2026-12-02): full-screen sandbox, slide-out menu of windows, drop-in socket with win checks, tool budget; Run (kill switch, permission prompts), Report, History and scope fence added 2026-12-03; mockup in `docs/design/agent-lab-hud.html`, see [[product-vision]] and [[2026-12-02-agent-lab-hud-redesign]]; 2026-12-05: the mockup is a layout reference only (its look is dropped) and the design pipeline is set up (`docs/DESIGN_PIPELINE.md`, [[2026-12-05-design-pipeline]]); first real build the same day: the app in `ui/` with the arena, slide-out menu, draggable Character and Bag windows, sample data only ([[2026-12-05-first-hud-interface]]); Socket, Run and Report windows added the same day with a scripted sample run ([[2026-12-05-socket-run-report-windows]]) | Restyle from my `AI-LAB` picks, one or two fetches a day: window frames done ([[2026-12-06-spotlight-window-frames]]), menu ring and Bag cards done ([[2026-12-07-menu-ring-and-bag-cards]]), Induction Button and window unfold done ([[2026-12-08-induction-button]], [[2026-12-08-window-unfold]]), Menu button moved to the bottom centre and the top bar removed ([[2026-12-08-menu-bottom-no-top-bar]]); Metrics window and an instructions box in Run added ([[2026-12-07-metrics-and-instructions]]); Forge window makes own tools as small files ([[2026-12-07-forge-own-tools]]); the Socket puts my own project in scope with one button ([[2026-12-07-socket-scope-command]]); the Character lists the models really downloaded ([[2026-12-07-real-model-list]]); the Bag saves and equips bags ([[2026-12-07-saved-bags]]); the Sandbox window shows who can talk to whom ([[2026-12-07-sandbox-window]]); the Character adds and picks a hosted model such as Claude, its key saved later from the screen and used only by a model gateway ([[2026-12-08-hosted-models]]); Run is wired to `agent/` through the UI bridge ([[2026-12-06-connect-screen-to-lab]]), History, Transcript ([[2026-12-06-history-window]]) and Train ([[2026-12-06-train-window]]) windows built; next: first real run from the screen on the HOME PC (no look picks wait any more). Full list: [[2026-12-06-whats-left]] |
| M8 Expert-iteration loop (the core engine) | Plumbing built (2026-12-03, [[2026-12-03-m8-training-data-plumbing]]): each run saves its transcript and tool list, `training/prepare_dataset.py` keeps only runs whose win check proved a breach (a newly solved scoreboard challenge, or on my own apps a referee win, [[2026-12-08-breach-referee]]), and writes them as Hugging Face chat rows with tool calls that `train_qlora.py` reads; not run live | The proof scripts' network lock is built too ([[2026-12-03-run-python-network-lock]]), so runs no longer need my `y` per script. Next on the HOME PC: many runs, build the dataset, fine-tune, score |

**Work order (2026-11-28):** M3 → M6 tools → M8 loop (with M5 inside it) → M6 fixes → M7.
M4 is optional. Why: see the strategy section above. Since 2026-12-05 the M7 interface is built in
parallel in the cloud, while the backend runs happen on the HOME PC ([[2026-12-05-design-pipeline]]).

**Current focus (2026-12-08):** the first proven breach on one of **my own apps**, driven by a capable
hosted brain ([[2026-12-08-capable-brain-pivot]]). The rig is complete: the Character picks a hosted
model such as Claude's API through a model gateway that holds the key ([[2026-12-08-hosted-models]]),
the Socket puts my app in scope and sets a referee of secret markers ([[2026-12-08-breach-referee]]),
and Report and History show the proven breaches. The steps are "The quick loop, from the screen" in
`docs/ADD_A_PROJECT.md`. The screen (M7) has all my look picks in ([[2026-12-08-induction-button]],
[[2026-12-08-window-unfold]]); scheduling and the weights view wait for real runs. The local
train-and-fine-tune path is parked as a proof of concept: it proved the chain from run to trained
adapter on the CPU ([[2026-12-07-home-pc-poc-run]]), but `qwen3:4b` proved no breach. Earlier history:
the laptop baseline ([[2026-11-30-juice-shop-baseline-run]]), the tools and training plumbing built in
the cloud ([[2026-12-03-agent-tool-layer]], [[2026-12-03-m8-training-data-plumbing]],
[[2026-12-03-run-python-network-lock]]), and the HOME PC set up on 2026-12-03. What's left:
[[2026-12-06-whats-left]].
**Blocked on:** horsepower, not software. Either my own API key for the hosted brain (fastest, paid
per run) or better hardware / a rented cloud GPU. The free local model runs today but finds little
because it's weak. The rest of the backend list (more targets, write-type breaches for the referee,
the fix loop, unattended runs) waits for the first real run, instead of piling up untested code.

### Next HOME PC session (checklist)

Things only the HOME PC can do, in order. Cloud sessions add to this list; tick an item off by
deleting it once done.

1. **First run on my own app with the capable brain**: add my API key in the Character window, then
   follow "The quick loop, from the screen" in `docs/ADD_A_PROJECT.md`. Start the sandbox with
   `docker compose up -d --build` so the model gateway runs.
2. **First proven breach**: the first try on 2026-12-07 proved nothing (`qwen3:4b` mapped pages for
   10 steps and stopped, [[2026-12-07-home-pc-poc-run]]). Try again with a more focused task. Run `qwen3:4b` on Juice Shop with the web-breach bag, from the screen
   (`docker compose exec toolbox python -m agent.ui_bridge`, then `cd ui && npm run dev`, Start) or
   the command line. This is also the first real test of the screen's bridge, and of the
   "sent back to work" nudge: watch whether the model uses the extra chances.
3. **Optional, for `qwen3:8b`**: raise Docker's memory in `%UserProfile%\.wslconfig` (e.g. `memory=12GB`),
   then restart Docker. See `docs/MODEL_SETUP.md`.
4. **Score it**: `python eval/score.py runs/<run-id>/findings.json eval/juice_shop_expected.yaml --label <model>`.
5. **Parked 2026-12-08, only if the local path is picked back up. Load the trained model back into Ollama**: the CPU training ran on 2026-12-07 (49 seconds, adapter
   saved and loads back in Python, `training/outputs/poc-v1`), but the pinned Ollama 0.6.8 refuses
   the merged folder (`unsupported architecture "Qwen3ForCausalLM"`, [[2026-12-07-home-pc-poc-run]]).
   Convert it to GGUF with llama.cpp's `convert_hf_to_gguf.py` (needs my OK to download llama.cpp),
   or raise the Ollama pin if a newer version imports Qwen3. Then pick `poc-v1` on the Character
   sheet and run it once.

### The milestones in detail

Working back from the end state. They run in the work order above, not by number. Each milestone is useful on its own, and a run counts only when the agent **proves a breach** (reads data it shouldn't, logs in as another user), not when it flags a weak header. The TL;DR above says what is built so far. You can already drop in any project you own with `scripts/add_target.py`. Times assume part-time work.

#### M0. Foundation, scope and local model (week 1)

- Pick one project as the pilot. Write its one-page threat model and its `scope.yaml`.
- Set up the training/serving machine with NVIDIA drivers, CUDA, Docker and Ollama. Download a base model sized for your GPU.
- Deploy OWASP Juice Shop, DVWA and crAPI in Docker as practice targets.
- *Exit:* the base model answers through Ollama, and the sandbox reaches only the practice targets and your pilot's staging copy.

#### M1. Baseline scanners in CI (week 1 to 2)

- Add Semgrep, Gitleaks, Trivy (and Checkov if you use IaC) as GitHub Actions on every PR, output in SARIF. Run ZAP baseline and Nuclei on a schedule.
- *Exit:* every PR gets a security report; you've manually fixed the top 5 real issues and know what noise looks like.

#### M2. Agent on the untrained base model (weeks 2 to 3)

- Wrap each scanner as a tool that enforces scope. Build the agent loop with a free framework (smolagents, PydanticAI or LangGraph) pointed at Ollama's API.
- Agent runs scanners, reads relevant source, dedupes, rejects false positives with a reason, ranks findings.
- **Log every run as a transcript.** The winning ones become the training data in M8, picked by the
  scoreboard proof, not by hand (2026-12-03).
- *Exit:* the agent completes a full assessment of Juice Shop end to end, however imperfectly.

#### M3. Benchmark before training (week 4)

- Build the eval: practice apps with known breaches, a few of your own apps with seeded flaws, plus knowledge questions. Score a finding only when the breach is **proven** (data read, access gained), so weak-header noise doesn't inflate it.
- Score recall (breaches achieved), precision (real vs noise), valid tool calls, and whether a fix closes the hole.
- *Exit:* a baseline scorecard for the untrained model. Every training run must beat it. [scorer built]

#### M4. Warm-up datasets (optional, any time)

- Not a prerequisite for training: the main data comes out of the M8 loop. Use this only if a
  warm-up round helps, for example a few hundred clean web CTF write-ups.
- Convert the public datasets into chat-format examples; verify, deduplicate, scrub secrets, hold out a test split.
- *Exit:* a small, clean warm-up set that measurably helps on M3, or a decision to skip it.

#### M5. Fine-tune on the loop's wins (inside M8)

- Train on the proven-breach transcripts the M8 loop kept. QLoRA SFT with Unsloth; evaluate on M3 after every run; adjust data, not just hyperparameters.
- Merge the best adapter, quantize to GGUF, serve via Ollama, re-run the full agent benchmark.
- **Model versioning and export** (wanted 2026-12-07, not built): save a trained model to reuse in
  another sandbox or elsewhere, as the LoRA adapter or as one GGUF file (adapter merged into the
  base). The clean version is a "Save this model" button on the Character sheet that merges,
  exports and registers it in Ollama so it appears in the model list. Comes after the PoC's
  load-back step works ([[2026-12-07-small-model-strategy]]).
- *Exit:* the tuned model clearly beats the baseline on your scorecard (for example +15 points recall at equal precision) without losing tool-calling reliability.

#### M6. Attack tools and fix loop (tools half right after M3)

- **Tools half, pulled forward:** give the agent a shell, a browser, an intercepting proxy (ZAP), ffuf, sqlmap and a Python sandbox to write PoCs; test accounts for authorization tests. Risky actions pause for approval. Add the scaffolding (recon → hypothesise → exploit → verify, a scratchpad, proof stated before any win), retrieval (Exploit-DB, the wiki, past wins) and playbooks. Score again on M3: this is the biggest gain before any training.
- **Fix half, after the loop works:**
  for each verified finding, it opens a PR with patch and regression test, then re-attacks to confirm.
- *Exit:* it proves at least 10 Juice Shop challenges and at least one real issue in your pilot, and fixes land in under a day.

#### M7. Interface and scheduling (weeks 11 to 13)

- Dashboard: projects, scope editor, Run button, live log, findings, kill switch, model version in use.
- Grows toward the visual agent lab on [[product-vision]]: model picker, a picture of the sandbox, a tool shelf, drag-in targets. The training and weight panels (capabilities 5 and 6) come later, after the M8 loop works.
- Nightly deep runs, PR-level light runs, trends; onboard your other projects.
- *Exit:* all your projects are covered, and retraining the model is a repeatable monthly job.

#### M8. Expert-iteration loop: the core engine (after the M6 tools)

- This is how the model improves, not an optional extra. It produces the training data.
- Collect many practice apps, each with a **machine-checkable win condition** ("read the secret file", "log in as admin"). Start with Juice Shop's scoreboard, then WebGoat and crAPI.
- Expert iteration ([[expert-iteration]]): run each app many times, log every attempt, keep only the proven breaches, fine-tune on them with the QLoRA pipeline (M5), repeat. No new training code.
- True reinforcement learning (GRPO/PPO) only once expert iteration stops improving; the reward is a **verified breach**.
- The real work is a reliable win-checker per app, not the training. A sloppy checker teaches the model to cheat.
- *Exit:* the model's breach rate across the app library climbs round over round.

## Skills you'll need

You don't need all of these before starting; each milestone pulls in the ones it needs.

| Skill | Why it matters | Needed by | How to build it fast |
| --- | --- | --- | --- |
| Web app security basics (OWASP Top 10, API Top 10) | To judge whether a finding is real and how bad | M1 | PortSwigger Web Security Academy (free labs) |
| Using the core tools by hand (Burp/ZAP, nmap, Semgrep) | You can't supervise an agent doing what you've never done | M1 | Run each against OWASP Juice Shop |
| Python or TypeScript | Agent loop, tool wrappers, dashboard | M2 | Build the tool wrappers as you go |
| LLM tool use / agent patterns | Defining tools, managing context, retries | M2 | Ollama tool-calling docs, smolagents tutorials |
| Docker and basic networking | Sandboxing, egress allowlists, staging copies | M0 | Docker Compose with an internal network |
| CI/CD (GitHub Actions) | Scans on every PR, auto-fix PRs | M1, M6 | Add one workflow per scanner |
| Threat modeling (STRIDE), see [[threat-modeling]] | Telling the agent what matters per app | M3 | One page per project: assets, entry points, trust boundaries |
| Evals and measurement | Proving the agent improves, deciding on fine-tuning | M3 | Seeded-bug benchmark + a scoring script |
| Fine-tuning (LoRA, datasets) | Core of this path: dataset building, QLoRA, evaluation | M4, M5 | Unsloth notebooks, Hugging Face TRL docs; practice on a tiny 1B model first |

## Tools and stack

Use proven open-source scanners as the agent's hands; the model's job is choosing, chaining and interpreting them.

| Layer | Pick | Alternatives | Notes |
| --- | --- | --- | --- |
| Model (brain) | Your fine-tuned open model, served by Ollama or llama.cpp | vLLM for speed; the untuned base model as a fallback | A small model for bulk triage, your largest for exploitation reasoning |
| Agent framework | smolagents or a plain tool-use loop | LangGraph, PydanticAI | Keep it simple: tools + loop + memory file |
| Tool protocol | MCP servers wrapping each scanner | Direct function tools | Open MCP clients work with Ollama-based agents |
| Static analysis (SAST) | Semgrep, CodeQL | Bandit (Python), gosec (Go) | Run in CI and give results to the agent |
| Dependencies and images | Trivy, OSV-Scanner | Grype, Dependabot | Trivy also covers IaC and containers |
| Secrets | Gitleaks | TruffleHog | Scan full git history once |
| IaC / cloud config | Checkov | tfsec, Prowler (AWS) | Only if you use Terraform/K8s/cloud |
| Dynamic web (DAST) | OWASP ZAP (headless API) | Burp Suite Pro, Caido | ZAP is scriptable and free |
| Templated vuln checks | Nuclei | Nikto | Huge community template library |
| Recon / network | nmap, httpx, ffuf | masscan, gobuster | Only against your scoped hosts |
| Targeted exploitation | sqlmap, custom Python requests | Metasploit (only in lab) | Agent writes small PoC scripts in the sandbox |
| Sandbox | Docker Compose on an isolated network; or a dedicated VM | Firecracker, a cheap cloud VPS | No route to the internet except allowlisted targets |
| Knowledge (RAG) | OWASP cheat sheets, ASVS, CWE, your threat models and past findings | HackTricks, PayloadsAllTheThings | Small vector store or just files in the repo |
| Practice targets | OWASP Juice Shop, DVWA, crAPI, WebGoat | HackTheBox, PortSwigger labs | Also your benchmark for evals |
| Interface | Next.js or FastAPI + simple React dashboard; GitHub PRs for fixes | Streamlit for a fast first version | Start in the terminal before building a UI |
| Findings store | SQLite or Postgres; SARIF format | DefectDojo | SARIF plugs into GitHub code scanning for free |

## Safeguards: keep testing on targets you own

These are [[defense-in-depth]] applied to the lab.

Enforce scope in code and network, never only in the prompt, because a model can misread or be misled by text it finds in a target.

1. **Scope file per project** (`scope.yaml`): allowed repos, hostnames, IP ranges, ports, allowed test types, and forbidden actions. Every tool wrapper checks the target against it before running and refuses otherwise.
2. **Network egress allowlist.** The sandbox can reach only scoped hosts plus the model API. Use Docker internal networks or firewall rules; DNS resolves only allowlisted names.
3. **Test staging, not production.** Point the agent at a staging copy or local Docker copy with fake data. Production gets only passive checks (headers, TLS, exposed ports) and only if you explicitly enable it.
4. **Proof of ownership for anything public.** Before adding a domain, require a DNS TXT record or a file at `/.well-known/` that only you could place, the same way certificate authorities verify domains.
5. **Human approval for risky actions.** Destructive or noisy steps (brute force, data writes, DoS-like load, Metasploit modules) pause for your click.
6. **No real credentials in the sandbox.** Use test accounts and throwaway API keys; scope cloud credentials to read-only.
7. **Rate limits and kill switch.** Cap requests per second per target and give the dashboard a stop button that kills the container.
8. **Full audit log.** Record every command, request and model message per run so you can review exactly what was done.
9. **Treat target content as untrusted.** Pages, code comments and responses can contain prompt injection ("ignore your scope"). The agent's tools enforce scope regardless of what the model is told.
10. **Third-party services.** Hosting providers and SaaS you use have their own testing policies (e.g. AWS, Vercel, Cloudflare). Read them before testing anything hosted there, and never test their infrastructure itself.

## Other decisions, costs, risks and next step

**Decisions to make early**

| Decision | Recommended default | Revisit when |
| --- | --- | --- |
| Where it runs | Your GPU machine for the model; scanners in Docker or a VM, isolated from your daily files | You need it in CI only |
| Hosted vs local model | For my own apps: a capable hosted model, Claude's API recommended, paid per run with my own key (since 2026-12-08). Local open model stays the free proof of concept | Local hardware gets strong enough, or a rented GPU makes training worth it |
| First interface | Terminal first, then a web dashboard | After M3 works end to end |
| What to test first | Your most exposed web app or API | Each new project gets a threat model first |
| Autonomy level | Agent proposes, you approve exploitation and fix PRs | Once false positives are under ~10% |
| Fine-tune or not | Yes, but only after the M3 baseline and the M6 tools, and only on proven-breach transcripts from the M8 loop | Every retrain: it must beat the last score |

**Rough costs** (approximate, from general knowledge, not quoted prices): scanners are free and open source; models are free to download and there are no API fees. The real costs are electricity (a high-end GPU draws roughly 300 to 450 W under load, so a 6-hour run is about 2 to 3 kWh) and your time building the dataset. If a run needs a bigger GPU than yours, renting one costs a few dollars an hour.

**Main risks**

- *Noise fatigue*: too many unverified findings. Fix: require a reproduction before a finding is reported.
- *Scope escape*: the agent hits something you don't own. Fix: the network-level safeguards above.
- *Damaging staging data*: Fix: disposable environments rebuilt per run.
- *Over-trust*: AI testing complements, not replaces, a professional pentest before a major launch.

**Next step:** see "Current focus" and the "Next HOME PC session" checklist above. The steps for
pointing the agent at my own app are "The quick loop, from the screen" in `docs/ADD_A_PROJECT.md`; the
full setup is in `docs/HOME_PC_SETUP.md`.
