---
title: 2026-12-12 first breach attempt - the brain is the wall
type: log
tags: [note, security, ai]
date: 2026-12-12
created: 2026-12-12
updated: 2026-12-12
status: seed
---

# 2026-12-12 first breach attempt - the brain is the wall

## Goal

Produce the project's first proven breach: the agent, with a capable brain, breaching OWASP Juice
Shop in the sealed sandbox and having the scoreboard referee log it as proven. Then capture a short
demo clip of the loop (Socket to Run to Transcript to Report to History).

## What was done

- Re-cloned the repo fresh on the HOME PC (history was rewritten 2026-12-11), brought the lab up on
  the plain CPU compose (AMD, no NVIDIA), started the HUD and the `ui_bridge`.
- Added a hosted **Claude Sonnet 5.5** brain in the Character window (own API key, verified working).
- **Ran the agent twice with Claude, both failed before acting**, revealing two things:
  1. **Bug (fixed):** Sonnet 5.5's OpenAI-compatible endpoint rejects the `temperature` parameter the
     agent always sent (`400 ... temperature is deprecated for this model`). Fixed in `agent/llm.py`:
     drop `temperature` when a model rejects it, learned once per run. Added a test. All green.
  2. **Hard wall:** with temperature fixed, Claude returns `finish_reason: content_filter`, empty, for
     any task stating an offensive goal (attack / breach / exploit / "solve challenges"), even with
     honest authorized-test framing. Deterministic. The only wordings that passed required stripping
     every offensive word and the app name - i.e. a jailbreak. We refused to do that.
- **Switched to the local `qwen3:4b`** (no such filter). It ran the loop properly - browse, find_paths,
  sqli_test (sqlmap), run_python - with approvals auto-answered. But it did **not** prove a breach:
  it looped on `/login` (the Angular SPA page) and never found the real login API `/rest/user/login`,
  and each CPU inference grew to 8-15 min as context built up until a call hit the `timeout: 900`s and
  crashed the run at step 21 (~2.5 hrs).
- Confirmed the whole engine works end to end: loop, tools, sqlmap, the SQLi approval gate, sandbox
  isolation and the scoreboard referee all functioned. The missing piece is purely the model.
- Updated the README's "Where it stands" to this state: engine proven, no breach yet, the model is
  the limit, and the three paths forward.
- Corrected `docs/MODEL_SETUP.md` and `docs/ADD_A_PROJECT.md`: a hosted brain must come from a
  provider that permits authorized security testing, not Claude's API.

## Decisions (and why)

- **Claude's API cannot be the breach brain.** Its safety layer refuses offensive security operations
  against recognizable vulnerable apps, regardless of key, budget or honest authorization framing.
  This overturns the 2026-12-08 default of "Claude's API recommended" for the capable hosted brain
  ([[2026-12-08-capable-brain-pivot]]). A capable hosted brain is still the fast path, but it must be a
  provider/model whose terms permit authorized security testing - not Claude.
- **We do not engineer around a model's safety refusal.** Wording a prompt to slip past the content
  filter is building a jailbreak into the lab; refused on principle (the auto-mode guard flagged it too).
- **qwen3:4b on this box is not enough for an autonomous breach:** too weak to find the exploit, and too
  slow on CPU to finish before the step timeout. qwen3:8b OOMs on the HOME PC's 8 GB.

## Open questions / next steps

Three paths to the first proven breach, for the owner to choose:

1. **A capable non-Claude hosted model** whose provider permits authorized security testing. Fast,
   capable, no hardware ceiling; fits the "pay for a capable hosted brain for my own apps" call, just a
   different provider. The `temperature` fix makes any such model work. *Recommended.*
2. **Rent a cloud GPU** and run a bigger open model (14B+): no refusals, matches "rent when it's worth
   it", but setup and cost.
3. **Keep local and fine-tune** a small model for this exact job (the expert-iteration roadmap):
   cheapest, slowest to pay off.

Also found: the agent crashes to `state: error` when an LLM call times out, instead of ending
gracefully - a robustness fix worth doing later.

## Connections

- [[roadmap]]: the chosen-path section updated by this session's finding
- [[ai-security-lab-project]]: hub decision and status updated
- [[2026-12-08-capable-brain-pivot]]: the decision this finding corrects (Claude as default brain)
