---
title: 2026-12-03 agent tool layer
type: log
tags: [note, security, ai]
date: 2026-12-03
created: 2026-12-03
updated: 2026-12-03
status: seed
---

# 2026-12-03 agent tool layer

## Goal

Build the M6 tools half from a laptop with no model and no Docker: give the agent the tools it
lacked in the M3 baseline, each behind the scope guard, unit-tested in the cloud. Live runs wait
for the HOME PC.

## What was done

- `browse`: opens a page like a browser. One shared session per run keeps cookies (so a login
  sticks), follows redirects only while they stay in scope, and lists the page's links, forms
  and text instead of raw HTML, which is easier for a small model.
- `http_request` now uses the same session, and `keep_headers: true` keeps a header (such as a
  login token) for every later call.
- `find_paths`: tries about 45 common hidden paths (admin, backup, ftp, .git, ...) at the
  scope's rate limit. It first asks for a made-up page to learn the "not found" answer of
  single-page apps like Juice Shop, which answer every path with the same page, and skips it.
- `check_scoreboard`: the agent can read the Juice Shop scoreboard itself and see whether an
  exploit really proved a breach. The system prompt tells it to.
- `run_python`: a proof sandbox. The model writes a short Python script; it waits for the
  operator's yes (new test kind `proof` in `needs_approval`), and `agent/proof_guard.py` checks
  every network lookup and connection inside the script against scope and blocks starting
  other programs. Each script is saved under `runs/<run-id>/proofs/` as evidence.
- **Loadouts** (Admino asked for it): a loadout is the agent's bag of tools for one purpose,
  a short list in `loadouts/<name>.yaml` picked with `--loadout`. Deleting a line takes a tool
  out. Two examples: `web-breach` and `code-review`. Without a loadout it carries every tool.
- **MCP plug** (Admino's choice, a separate PR): a bag can borrow tools from an MCP server, a
  program that offers tools like a power strip offers sockets. List them as
  `mcp:<server>/<tool>` with the command that starts the server. New test kind `mcp`, in
  `needs_approval`, so every call asks first. Tested with a tiny fake server.
- 19 new tests against a tiny local fake site: 67 pass.

## Decisions (and why)

- **No ZAP and no real headless browser yet.** Both are heavy, and Juice Shop breaches go
  through its web API, which `browse`, `http_request` and `run_python` reach. Add them only if
  the HOME PC runs show the agent stuck without them.
- **The Python tool asks every time** (Admino's choice on 2026-12-03). A script could otherwise
  reach anything on the lab network; the guard inside Python plus the operator's yes plus the
  sandbox network make three locks ([[defense-in-depth]]). A script using `ctypes` could slip
  the Python-level guard, which is why the approval stays on.
- **The scoreboard is a tool, not only a report step**, so the agent can check its own proof
  mid-run instead of guessing; this is also the seed of the M8 win-checker
  ([[expert-iteration]]).

- **The bag is separate from the scope.** The loadout decides which tools the agent *sees*;
  scope.yaml still decides what any tool may *touch*. Removing a tool can only make the agent
  safer, so the scope guard stays the one lock.

- **MCP tools ask on every call.** The scope guard can't see inside someone else's program, so
  the server runs inside the sandbox and the operator approves each call ([[defense-in-depth]]).

## Open questions / next steps

- Run the agent with these tools against Juice Shop on the HOME PC and compare with the M3
  baseline.
- For the unattended M8 loop, the per-script approval needs a replacement (a network namespace
  or a proxy-only container) before `run_python` can run without a human.
- A way to mark one MCP server as trusted so its calls stop asking, once real ones are in use.
- Still to come in M6: the scaffolding (recon, hypothesise, exploit, verify), retrieval and
  playbooks.

## Connections

- [[ai-security-lab-project]]: the project this moved forward
- [[defense-in-depth]]: why the Python tool has three locks
- [[expert-iteration]]: the scoreboard check is the first win-checker the loop will use
