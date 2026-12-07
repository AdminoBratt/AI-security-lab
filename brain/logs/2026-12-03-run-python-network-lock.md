---
title: 2026-12-03 run_python network lock
type: log
tags: [note, security, ai]
date: 2026-12-03
created: 2026-12-03
updated: 2026-12-03
status: seed
---

# 2026-12-03 run_python network lock

## Goal

Let the [[expert-iteration]] loop (M8) run with nobody pressing yes, by locking the Python proof
tool (`run_python`) at the network level. The guard inside Python could be slipped with one
line ([[2026-12-03-m8-training-data-plumbing]]).

## What was done

- Proof scripts now run in a new `prover` container. The toolbox drops each script into a shared
  folder (the `proof-queue` volume); the prover runs it and writes the output back.
- The prover sits alone on a new internal `proof` network with a new `proof-proxy` container.
  The proxy forwards a web request only if `scope.yaml` (and `scope.d/`) allows it, re-reading
  the file each time. The prover's proxy settings point at it, so `requests` and `urllib` work
  as before.
- `agent/proof_guard.py` (the in-Python guard) is deleted. `proof` is no longer in
  `needs_approval`; adding it back makes every script wait for a yes again.
- `scripts/check_isolation.py` now also checks that the prover can't reach any lab service or the
  internet directly.
- Proven in real Docker in the cloud session, with small stand-in images: in-scope pages load
  through the proxy; an out-of-scope host gets "403 REFUSED"; the one-line `_socket` trick, raw
  sockets by name or by IP, and a child program all fail with "network unreachable" or "name not
  found". The isolation check passed.
- 9 new tests (proxy allows/refuses, prover round trip, no prover = nothing runs, the compose
  file keeps the prover alone with the proxy); 80 pass.

## Decisions (and why)

- **A separate container, not a network namespace.** The toolbox drops every Linux capability,
  so it can't make its own private network. Docker networks do the same job with plain compose
  settings, and nothing in the toolbox had to be loosened.
- **A shared folder, not a network link, between toolbox and prover.** That way the prover has
  no network path to the toolbox or anything else, only to the proxy.
- **The prover gets only its runner file, not the repo.** A script can't edit `scope.yaml` to
  widen its own fence; the proxy reads the repo read-only.
- **Only web traffic (HTTP and HTTPS) gets out.** Proof scripts prove web breaches; a raw
  connection to another port has nowhere to go. Add a different relay only if a target needs it.

## Open questions / next steps

- On the laptop or HOME PC: `docker compose up -d --build` once (two new services), then
  `python scripts/check_isolation.py`. The real toolbox image wasn't built in the cloud (no
  package downloads there), so the first real build is the final check.
- No rate limit inside the proxy yet; add one if proof scripts start hammering a target.
- MCP tools still ask on every call; the unattended loop needs a "trusted server" setting or
  loadouts without MCP tools.
- The prover and toolbox share the queue folder; one run at a time is assumed.

## Connections

- [[defense-in-depth]]: the lock moved from inside Python to the network
- [[ai-security-lab-architecture]]: new prover, proxy and `proof` network
- [[roadmap]]: M8 can now run unattended
