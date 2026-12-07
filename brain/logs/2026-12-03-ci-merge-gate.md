---
title: 2026-12-03 CI merge gate
type: log
tags: [note, security, ai]
date: 2026-12-03
created: 2026-12-03
updated: 2026-12-03
status: seed
---

# 2026-12-03 CI merge gate

## Goal

Make the project rules enforce themselves: every pull request gets an automatic check, and a red
check blocks the merge, instead of relying on each thread remembering the rules.

## What was done

- Reused what existed: the `tests` workflow already ran the full test suite on every push and
  PR, and the suite already includes the brain check (`test_real_brain_passes`).
- New `tests/test_leftovers.py`: fails on stray TODO/FIXME/XXX/HACK markers in code and on
  `shortcut:` comments not in the form `shortcut: <the limit>, <when to upgrade>`. Markdown is
  skipped, since notes may quote these words. Three existing comments used a semicolon and were
  fixed.
- New `.github/workflows/pr-rules.yml`: the PR description must contain `Ponytail applied` and a
  line starting with `Cleanup`. It re-runs when the description is edited.
- `CLAUDE.md` now states the PR description rule, so every session knows it.

## Decisions (and why)

- **Gate only objective things.** Whether code is truly dead is a judgment call; it stays with
  the threads and the coordinator.
- **Docker checks stay manual.** The isolation check and live breach runs need real Docker and
  the HOME PC, so they are not a cloud check.
- **Leftover scan is a test, not a new workflow**, so it also runs with `python -m pytest -q`.
- **Blocking needs branch protection.** GitHub shows red checks but only blocks the merge button
  when `main` has a rule requiring them. For a private repo on the free plan GitHub doesn't offer
  that rule (it needs GitHub Pro or a public repo), so until then the gate is a visible red X
  that says "don't merge", not a locked button.

## Open questions / next steps

- Decided: the red X stays a warning (free, repo stays private). Never merge a PR with a red
  `pytest` or `pr-description` check. If the repo ever gets GitHub Pro or goes public, add a
  ruleset on `main` requiring those two checks.

## Connections

- [[ai-security-lab-project]]: the decision is logged there
- [[defense-in-depth]]: another layer, this time on the process rather than the sandbox
