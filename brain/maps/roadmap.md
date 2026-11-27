---
title: Roadmap
type: map
tags: [note, security, ai]
aliases: [plan, milestones, roadmap ai security tester]
created: 2026-11-27
updated: 2026-11-27
status: growing
---

# Roadmap

The plan for the AI security tester, worked backward from the end state, with the live status
of every milestone. This page is the single source of truth for the plan: the project hub
([[ai-security-lab-project]]) links here instead of repeating it. Moved into the brain on
2026-11-27 from the original roadmap doc.

## TL;DR

**Chosen path: fully free and local.** An open-weight model you run and fine-tune on your own PC drives real security tools inside a sealed sandbox. No API costs.

**The lab is built and on GitHub:** [AdminoBratt/AI-security-lab](https://github.com/AdminoBratt/AI-security-lab). Milestones M0 to M5 are coded and tested in the cloud. The next real step is on your GPU PC: start the sandbox, download a model, and record the first baseline score.

**The goal is to breach a running system** the way a real attacker would (bypass login, reach another user's data, chain small flaws into a full compromise), not to flag every minor code smell. The benchmark scores proven breaches, and training rewards attempts that actually broke in.

**It attacks any project you own, not a fixed list.** One command (`scripts/add_target.py`) drops a project into the sandbox and adds it to scope.

The order: (1) sandbox and scanners [built], (2) agent on an untrained model [built], (3) baseline score, (4) dataset, (5) fine-tune and beat the baseline, (6) attack-and-fix loop, (7) dashboard, (8) optional breach gym that learns from many apps.

One honest caveat: an 8B to 32B model you tune at home is weaker than the top hosted models at long multi-step reasoning. Strong tooling, narrow training tasks, a good benchmark and the gym approach close much of that gap.

## Desired end state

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

Every specific dataset I've evaluated has a card, listed with its verdict on [[datasets]]. Where to find more, and the main loop that makes training data in the lab itself (M8), is on [[data-sources]]. This section is the general plan.

**The most valuable data is task-shaped, not textbook-shaped.** Facts about CVEs are mostly already in the base model; what it lacks is practice doing *your* jobs: "here is code, find the bug", "here is scanner output, which hits are real", "here is a finding, write the patch", "here is a tool result, what's the next tool call".

| Dataset | Teaches | Source type | Use it for |
| --- | --- | --- | --- |
| CVEfixes, BigVul, DiverseVul, PrimeVul | Vulnerable code next to its real fix commit | Public research datasets | Find-the-bug and write-the-fix pairs (PrimeVul has the cleanest labels) |
| NIST Juliet / SARD test suites | Thousands of labeled CWE examples in C, Java, C# | Public (NIST) | Bug-class recognition |
| OWASP cheat sheets, ASVS, CWE, CAPEC, MITRE ATT&CK | Correct defensive guidance and attack taxonomy | Public docs | Q&A pairs and RAG (better as retrieval than training) |
| Sigma rules, Nuclei templates, Semgrep rules | Detection logic and what vulnerable patterns look like | Open-source repos | Defense side: writing detections and rules |
| CTF writeups, HackTricks, PayloadsAllTheThings | Attack reasoning step by step | Public, check each license | Multi-step attack examples |
| **Your own lab transcripts** | Correct tool calls against Juice Shop, DVWA, crAPI and your staging apps | You generate them in M2 and M4 | The single most valuable set: it teaches your exact tools and format |
| **Your labeled findings** | Real vs false positive, with a reason | Your triage history | Triage accuracy, less noise |
| CyberMetric, CTIBench, SecQA, CyberSecEval | Security knowledge and safety scores | Public benchmarks | **Evaluation only**, never train on them |

How to build the training set:

1. Convert each source into chat-format examples in your base model's template (system, user, assistant, tool messages).
2. Generate more examples with the base model itself, then **keep only ones you verified** (the exploit really worked, the patch really passed the test).
3. Deduplicate, strip any real secrets or personal data, and hold out about 10% for testing.
4. Aim for quality over size: 3,000 to 20,000 clean examples beats 500,000 noisy ones for a LoRA.

## Fine-tuning method

**Use QLoRA with Unsloth (or Axolotl / Hugging Face TRL).** It's free, runs on one consumer GPU, and trains only small adapter weights on top of the frozen base model.

1. **SFT (supervised fine-tuning)** on the dataset above. Typical starting settings: LoRA rank 16 to 64, learning rate around 2e-4, 1 to 3 epochs, sequence length 4k to 8k tokens.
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
| M0 Foundation, scope and local model | Code built and tested in the cloud | Start the sandbox on the GPU PC, run `scripts/check_isolation.sh` |
| M1 Baseline scanners in CI | Built: gitleaks, semgrep, trivy and tests run on every push | Copy `security-scans.yml` into my other projects |
| M2 Agent on the untrained base model | Code built | First full run against Juice Shop on the GPU PC |
| M3 Benchmark before training | Scorer built (`eval/score.py`) | Record the baseline score (about three runs) |
| M4 Dataset | Builder built (`training/prepare_dataset.py`) | Add data after the baseline exists |
| M5 Fine-tune and iterate | Script built (`training/train_qlora.py`) | Needs the GPU and the M3 baseline |
| M6 Active attacker and fix loop | Not started | |
| M7 Interface and scheduling | Not started | |
| M8 Breach gym (optional) | Not started; targets and the loop are listed on [[data-sources]] | Juice Shop scoreboard as the first win-checker |

**Current focus:** M3 on the GPU PC: start the sandbox, download a model, and record the first
baseline score. **Blocked on:** me running it on the GPU PC, planned for a later session (not
started as of 2026-11-27). Telling Claude the GPU model and VRAM first will settle the model size.

### The milestones in detail

Working back from the end state. Each milestone is useful on its own, and a run counts only when the agent **proves a breach** (reads data it shouldn't, logs in as another user), not when it flags a weak header. The TL;DR above says what is built so far. You can already drop in any project you own with `scripts/add_target.py`. Times assume part-time work.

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
- **Log every run as a transcript.** You'll correct and reuse them as training data.
- *Exit:* the agent completes a full assessment of Juice Shop end to end, however imperfectly.

#### M3. Benchmark before training (week 4)

- Build the eval: practice apps with known breaches, a few of your own apps with seeded flaws, plus knowledge questions. Score a finding only when the breach is **proven** (data read, access gained), so weak-header noise doesn't inflate it.
- Score recall (breaches achieved), precision (real vs noise), valid tool calls, and whether a fix closes the hole.
- *Exit:* a baseline scorecard for the untrained model. Every training run must beat it. [scorer built]

#### M4. Dataset (weeks 4 to 6)

- Convert the public datasets into chat-format examples; add your corrected M2 transcripts and labeled findings.
- Verify generated examples, deduplicate, scrub secrets, hold out a test split.
- *Exit:* 3,000 to 20,000 clean examples, split by task (find, triage, tool use, fix, defend).

#### M5. Fine-tune and iterate (weeks 6 to 9)

- QLoRA SFT with Unsloth; evaluate on M3 after every run; adjust data, not just hyperparameters.
- Merge the best adapter, quantize to GGUF, serve via Ollama, re-run the full agent benchmark.
- *Exit:* the tuned model clearly beats the baseline on your scorecard (for example +15 points recall at equal precision) without losing tool-calling reliability.

#### M6. Active attacker and fix loop (weeks 9 to 11)

- Give the agent HTTP tools, ffuf, sqlmap and a Python sandbox to write PoCs; test accounts for authorization tests. Risky actions pause for approval.
- For each verified finding, it opens a PR with patch and regression test, then re-attacks to confirm.
- Feed successful runs back into the dataset for the next training round.
- *Exit:* it proves at least 10 Juice Shop challenges and at least one real issue in your pilot, and fixes land in under a day.

#### M7. Interface and scheduling (weeks 11 to 13)

- Dashboard: projects, scope editor, Run button, live log, findings, kill switch, model version in use.
- Nightly deep runs, PR-level light runs, trends; onboard your other projects.
- *Exit:* all your projects are covered, and retraining the model is a repeatable monthly job.

#### M8. Breach gym (month 3+, optional, strongest)

- Collect many practice apps, each with a **machine-checkable win condition** ("read the secret file", "log in as admin").
- Expert iteration first: run each app many times, keep only the clean wins, fine-tune on them with the QLoRA pipeline, repeat. No new training code.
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
| Hosted vs local model | Local open model (free, your choice) | A training run needs more VRAM than you have: rent a GPU for a few hours |
| First interface | Terminal first, then a web dashboard | After M3 works end to end |
| What to test first | Your most exposed web app or API | Each new project gets a threat model first |
| Autonomy level | Agent proposes, you approve exploitation and fix PRs | Once false positives are under ~10% |
| Fine-tune or not | Yes, after the M3 baseline exists | Every retrain: it must beat the last score |

**Rough costs** (approximate, from general knowledge, not quoted prices): scanners are free and open source; models are free to download and there are no API fees. The real costs are electricity (a high-end GPU draws roughly 300 to 450 W under load, so a 6-hour run is about 2 to 3 kWh) and your time building the dataset. If a run needs a bigger GPU than yours, renting one costs a few dollars an hour.

**Main risks**

- *Noise fatigue*: too many unverified findings. Fix: require a reproduction before a finding is reported.
- *Scope escape*: the agent hits something you don't own. Fix: the network-level safeguards above.
- *Damaging staging data*: Fix: disposable environments rebuilt per run.
- *Over-trust*: AI testing complements, not replaces, a professional pentest before a major launch.

**Next step:** on your GPU PC, start the sandbox (`docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build`), run `scripts/check_isolation.sh`, download a model sized to your GPU, run the agent against Juice Shop about three times, and record a baseline with `eval/score.py`. Tell me your graphics card and I'll pick the model size. The full steps are in `docs/GPU_PC_SETUP.md`.
