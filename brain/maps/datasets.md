---
title: Datasets
type: map
tags: [note, ai, security]
aliases: [dataset catalog, training data, eval data]
created: 2026-11-27
updated: 2026-11-28
status: growing
---

# Datasets

The catalog of every dataset I've looked at for training or testing the model, each with a
**dataset card** in `sources/datasets/`. When I share a new dataset, Claude evaluates it, writes
its card from `templates/dataset.md`, and adds a row here (rule in `CLAUDE.md`). This is the
shopping list for the data pipeline in [[roadmap]] (M3 benchmark, M8 expert-iteration loop, M4 optional warm-up).

Where to look for more, and the main loop that makes training data in the lab itself, is on
[[data-sources]]. The guide to *what kind* of data matters is [docs/DATASETS.md](../../docs/DATASETS.md). This page
tracks the specific datasets.

## How a dataset is judged

1. **Is it task-shaped?** The model learns most from examples of doing the job (tool call →
   result → next call, code → bug, finding → fix). Descriptions and facts help much less,
   because the base model mostly knows them already.
2. **Does it serve breaching a running app?** Proven attack chains beat code-smell labels.
3. **Can I trust it?** Known origin, spot-checked rows, no made-up details.
4. **Can I use it?** The licence allows training, and sharing the model if I ever want to.
5. **Train or test, never both.** A dataset used to score the model must never be trained on.

Verdicts:

| Verdict | Meaning |
| --- | --- |
| `train` | Goes into the training set (M4) |
| `eval` | Held back for scoring only (M3), never trained on |
| `reference` | Useful knowledge for retrieval or writing prompts, not training |
| `reject` | Not worth the time; the card says why |
| `undecided` | Needs a spot-check or more information first |

## The catalog

| Dataset | What it is | Licence | Verdict | Use |
| --- | --- | --- | --- | --- |
| [[cybersecurity-attack-dataset-kaggle]] | 14k text descriptions of attack scenarios with MITRE IDs, detection and fixes | MIT | `reference` | Retrieval knowledge; maybe a small Q&A slice after a spot-check |
| [[cybersecurity-threat-detection-kaggle]] | Small table of network-traffic numbers labelled attack or normal | MIT | `reject` | None: it trains a traffic classifier, not an attacker |
| [[cybersecurity-attacks-defense-2026-kaggle]] | Snapshot of threat intel: OTX reports, exploited CVEs, bad IPs and domains | CC0 | `reference` | CVE part only; better to pull CISA KEV directly |
| [[cybersecurity-honeypot-attacks-kaggle]] | One day of connection records from one decoy server (2022) | CC BY 4.0 | `reject` | None: no payloads or commands, not web apps |

## Where the raw data goes

Raw files live in `training/data/raw/<slug>/` on the HOME PC. That folder is gitignored, so data
never goes to GitHub; only the cards do.
