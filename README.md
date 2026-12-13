# AI Security Lab: project overview

An autonomous security-testing agent, plus the harness, sandbox and evaluation loop around it.
The agent attacks software I own inside a sealed sandbox, and a run only counts when an
independent referee confirms the agent actually broke in.

Want to run it? [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md) has the quick start and every setup guide.

## Architecture

```mermaid
flowchart LR
  subgraph harness["Harness"]
    loop["Agent loop<br/>think, call a tool, read result, repeat"]
    bag["Tool layer<br/>loadouts (bags of tools) + MCP plug"]
    loop --> bag
  end

  subgraph backend["Model backend (swappable)"]
    ollama["Local open-weight model<br/>Ollama"]
    gateway["Model gateway<br/>holds the API key"]
    hosted(["Hosted model<br/>any OpenAI-compatible API"])
    gateway --> hosted
  end
  loop <--> ollama
  loop <--> gateway

  subgraph sandbox["Sandbox: Docker network with no internet"]
    guard{"Scope guard<br/>scope.yaml"}
    tools["Attack tools<br/>http, browser, nmap, nuclei, sqlmap, semgrep"]
    subgraph proofnet["Locked proof network"]
      prover["Prover container<br/>runs the agent's Python"]
      proxy{"Gatekeeper proxy<br/>checks scope.yaml"}
      prover --> proxy
    end
    target["Target<br/>Juice Shop or my own app"]
    guard -->|allowed| tools --> target
    guard -->|proof script| prover
    proxy -->|in scope only| target
  end
  bag --> guard

  subgraph evals["Evaluation"]
    referee{"Breach referee<br/>scoreboard flip or secret marker"}
    history[("Audit log, report, History")]
    train["Training data<br/>proven runs only"]
    referee --> history --> train
  end
  target -.->|what the app hands back| referee
  train -.->|fine-tune a better model| ollama
```

The full component list, with every boundary, is in the
[architecture page](brain/maps/ai-security-lab-architecture.md).

## The core idea: a run counts only when the breach is proven

Most security scanners produce a list of *possible* problems: a weak header, an outdated
library, a suspicious-looking query. Language-model agents make this worse, because a model can
write a confident report about a vulnerability it never actually exploited.

So the lab never lets the model grade its own homework. A run is scored by an objective
check that sits outside the model:

- **On a practice target (OWASP Juice Shop)** the referee reads the app's own scoreboard before
  and after the run. Only challenges that flipped to "solved" during the run count.
- **On my own apps**, which have no scoreboard, I plant a long random *secret marker* somewhere a
  stranger must never reach (another user's record, an admin page). The model is never told the
  marker. A breach is proven only when the marker comes back *through the app* in a tool
  response: not from the model's own text, not from reading source code.

Everything else the agent reports is shown as "flagged, does not count".

**Why this matters.** An outcome-based check is cheap to run, hard to fool, and gives the same
answer every time. That makes it useful three ways at once:

1. **Evaluation.** Comparing models, tools or prompts is meaningful, because "proven breaches per
   run" can't be inflated by a model that writes convincing prose.
2. **Safety of the claim.** A report I act on is backed by evidence the app itself produced.
3. **Training signal.** The same check is a *verifiable reward*. This is the idea behind
   reinforcement learning from verifiable rewards (RLVR), where a model is trained against a
   checker (unit tests, a math answer key) instead of a human's opinion. The lab uses its
   simplest form, **expert iteration**: run the agent many times, keep only the transcripts the
   referee confirmed, fine-tune on those, and repeat. The plumbing for that loop is built
   (`training/`); a full RL algorithm on top of the same reward would be a later step.

## What a clean pass means (and what it doesn't)

The referee makes the two possible outcomes of a run very different in strength.

**A win is strong evidence.** A proven breach means the app itself handed over something a stranger
must never see: a secret marker, or a scoreboard challenge flipped to solved. The model can't fake
that, so a positive result can be trusted and acted on.

**A clean pass is bounded evidence.** No win means "nothing *this* agent, with *these* tools, *this*
model and *this* step budget, knew to try got through". It says nothing about attacks the agent
never thought of, and the referee only sees breaches that reach a planted marker: a flaw that
changes state without leaking anything (say, resetting someone else's password) isn't caught yet.
It is the same asymmetry as any test suite: testing can show that bugs are there, never that they
aren't.

So a clean pass raises confidence; it is not a certificate that the app is secure. That confidence
grows with a stronger model, more tools, repeated runs and more markers in more places, and it sits
alongside the usual defences (code review, the scanners in CI), not instead of them. Reporting it
this way is a design choice: an eval is only useful if its claims never exceed what it actually
measured.

## Intended use: authorized testing only

This lab attacks things, so point it only at systems you own or have written permission to test.
That is the whole point of `scope.yaml`: the agent and its proof scripts can only reach the
targets listed there, and the sandbox has no route anywhere else. Keep it that way. Testing a
system without its owner's permission is illegal in most countries, whatever tool does it.

## Techniques used 

| Term | In this project |
| --- | --- |
| **Agent** | A tool-using loop (`agent/agent.py`): the model picks a tool, the harness runs it, the result goes back, until done or out of steps. If it stops without a proven breach it is sent back to work (up to 3 times). |
| **Harness** | Everything around the model: the loop, tool runner, scope guard, audit log, run limits and the operator approval prompts for risky actions. |
| **Tools / MCP** | Built-in tools plus *loadouts*: a YAML file per job listing which tools the agent carries. A loadout can also borrow tools from an MCP server, each call needing operator approval. |
| **Sandbox / guardrails** | Two independent locks. The Docker network has no route to the internet, and the scope guard refuses any target not in `scope.yaml`. Code the agent writes runs in a separate *prover* container whose only exit is a proxy that re-checks scope. The locks live outside the model, because pages the agent reads can try to trick it (prompt injection). |
| **Evals** | The breach referee above, a benchmark scorer (`eval/score.py`) and a History view of proven breaches per run and per model. |
| **Expert iteration / RLVR** | Only referee-confirmed runs become training rows (chat with tool calls); a LoRA adapter is fine-tuned on them (`training/train_cpu.py` on any CPU, `train_qlora.py` on an NVIDIA GPU). |
| **Model-agnostic backend** | One setting picks the model. Local open-weight models run through Ollama; any hosted OpenAI-compatible endpoint is reached through a *model gateway* that holds the API key, so the key never passes through the agent. |
| **Interface** | A React app (`ui/`) where every action is a button: pick the model, equip a loadout, add a target to scope, set a referee, start and stop runs, read the report. It drives the same command-line agent, so the same checks apply. |

## Engineering practices

- **CI as the merge gate.** Every push runs the test suite (115 tests: safety layer, referee,
  gateway, training data, scorer) plus free scanners (gitleaks, semgrep, trivy). Pull requests
  must state how the change was kept minimal and what it made obsolete.
- **Private data stays local.** Run logs, reports, targets, referee markers and API keys are
  git-ignored by design.
- **Documented decisions.** The `brain/` folder is a knowledge base kept up to date with every
  change: roadmap, architecture, dated work logs and the reasoning behind each decision.

## The second brain: how the project remembers

`brain/` is a knowledge base kept in the repo as plain Markdown (an Obsidian vault). It is part of
the engineering, not a side notebook:

- **What's in it.** The product vision (the north star every milestone traces back to), the
  roadmap as the single source of truth for milestone status, the architecture page, about 40
  dated work logs recording each decision and why, wiki pages for the ideas the project uses (for
  example expert iteration and defense in depth), and cards judging each candidate training
  dataset with a verdict.
- **How it's wired in.** `CLAUDE.md` tells every AI coding session to read it first and to update
  it at the end of every piece of work: write the log, move the roadmap row, record the decision.
  Slash commands (`/brain-log`, `/brain-ingest`, `/brain-ask`, `/brain-lint`) do the routine parts.
  A checker (`scripts/check_brain.py`) enforces its conventions and runs inside the test suite, so
  a pull request that breaks a link or skips the format fails CI. Another test fails if a
  top-level folder is missing from the architecture page.
- **Why it matters.** When AI agents write much of the code, the scarce thing is context: each new
  session starts with no memory. The brain is that memory, kept current as a side effect of the
  work, so any session (or any person) can pick the project up with the full picture and the
  reasons behind it. It is the same discipline as design docs and decision records on a team,
  enforced by the merge gate rather than by good intentions.

## Where it stands

- **The engine is proven end to end.** On real hardware, against OWASP Juice Shop: the agent loop
  ran, the tools worked (browsing, hidden-path finding, sqlmap, Python proof scripts), the approval
  gate stopped each SQL-injection test until it was approved, the sandbox stayed sealed, and the
  scoreboard referee scored the run. The training chain was also proven once on a CPU: proven runs
  filtered into a dataset, a small model (Qwen3-0.6B) fine-tuned in 49 seconds, the adapter saved
  and loaded back.
- **First breach proven — free and fully local.** The agent proved its first real breaches on
  OWASP Juice Shop's own scoreboard (two challenges: logging in as the administrator, and the
  weak-password challenge). It ran `sqlmap`, correctly ruled out SQL injection on the login, then
  pivoted to the weak default admin credentials and confirmed admin access — real multi-step
  reasoning. This runs **fully locally**: **Qwen3.6-35B** on an AMD Radeon RX 5700 through
  [colibri](https://github.com/JustVugg/colibri), an engine that streams a big model's experts from
  disk and uses any GPU via Vulkan. No paid API, and the model has no internet. The free models that
  fit the hardware before (up to `qwen3:4b`) were too weak and the referee correctly scored them
  zero; a model roughly 9× larger cleared the bar.
- **Honest limits.** It is slow — about **6 tokens/second**, so a 13-step run took roughly half an
  hour — and so far it has only been run against Juice Shop. A big local model runs on the host for
  the GPU, so one small change lets the sandboxed agent reach it through the gateway.
- **Next step:** run it against more targets, including my own apps with a secret-marker referee,
  and measure how far the same setup gets. Details in the [roadmap](brain/maps/roadmap.md) and the
  [run log](brain/logs/2026-12-13-colibri-first-local-breach.md).
- **Trust ceiling.** A clean run is confidence, not a certificate: see
  [what a clean pass means](#what-a-clean-pass-means-and-what-it-doesnt).

## Read more

- [Getting started: quick start, folders and setup guides](docs/GETTING_STARTED.md)
- [How it works](docs/HOW_IT_WORKS.md)
- [Architecture, every part and boundary](brain/maps/ai-security-lab-architecture.md)
- [Roadmap and milestone status](brain/maps/roadmap.md)
- [The second brain: setup and conventions](docs/SECOND_BRAIN.md)

Licence: [MIT](LICENSE).
