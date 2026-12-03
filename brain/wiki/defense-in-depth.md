---
title: Defense in depth
type: wiki
tags: [framework, security]
aliases: [layered security]
created: 2026-11-27
updated: 2026-12-03
source: own thinking
status: seed
---

# Defense in depth

**Protect a system with several independent layers, so that when one fails the others still stop the attack.**

## Core idea

No single control is perfect. A firewall gets misconfigured, a password leaks, a library has
a bug. If each layer is independent, an attacker has to beat all of them at once, which is far
harder than beating one. It's the castle with a moat, a wall and a locked keep.

## Key principles

- Assume every single layer will fail at some point
- Make layers independent: one mistake shouldn't break two layers
- Mix kinds of control: prevent (block it), detect (notice it), respond (contain it)
- Put the strongest layers closest to what matters most

## Examples

- The [[ai-security-lab]] itself: the agent's scope guard refuses out-of-scope targets, *and*
  the sandbox network has no internet, *and* every action is written to an audit log. A bug
  in the scope guard alone can't reach the internet.
- The lab's first real run (2026-11-29, [[2026-11-29-laptop-sandbox-proven]]): the tiny model
  asked to fetch example.com, the scope guard refused it, and the model then wrongly reported
  success. The locks held even though the model was wrong, and the audit log showed the truth.
- The Python proof tool (2026-12-03, [[2026-12-03-agent-tool-layer]]): a guard inside Python
  refuses out-of-scope connections, but a clever script could slip it, so the operator also
  approves every script and the sandbox network still has no internet. A one-line `_socket` call
  did slip it, so the same day the lock moved into the network ([[2026-12-03-run-python-network-lock]]): scripts run in a container
  whose only neighbour is a scope-checking proxy. A lock the attacker's own code runs beside is
  weaker than a wall it can't touch.

## Connections

- [[inversion]]: the way to find which layer is missing is to ask how you'd get through
- [[threat-modeling]]: decides which layers a given system actually needs

## Source

- Own thinking; a standard idea in security engineering
