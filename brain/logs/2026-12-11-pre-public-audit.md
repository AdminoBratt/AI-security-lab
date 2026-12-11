---
title: 2026-12-11 pre-public audit
type: log
tags: [note, security]
date: 2026-12-11
created: 2026-12-11
updated: 2026-12-11
status: seed
---

# 2026-12-11 pre-public audit

## Goal

Check the repo is safe to make public: no secrets in the full git history, no personal machine
paths, and a clear "authorized testing only" note.

## What was done

- Scanned every commit on every branch for API keys, tokens and private keys: none found. The
  git-ignored files (hosted model keys, raw training data, run output, own-app referees and
  scope files) were never committed.
- Searched the files and the history for personal machine paths: none found.
- Added an MIT `LICENSE`.
- Added an "Intended use: authorized testing only" section to the README, next to the
  clean-pass section, pointing at `scope.yaml` as the fence.
- Removed the "the repo is private" line from the laptop setup guide.

## Decisions (and why)

- History was not rewritten: nothing secret was found, and rewriting is the owner's call.
- MIT licence, copyright held under the GitHub name rather than a personal name: the usual
  open licence, and it keeps the real name out of the repo.
- Commit history rewritten so every commit shows the GitHub no-reply address instead of a
  personal email. The owner approved it knowing it can't be undone and local copies need a
  fresh clone.

## Open questions / next steps

- Once public, GitHub's free branch rules can make CI a real merge lock instead of a warning.

## Connections

- [[ai-security-lab-project]]: the project this audit prepares for going public
