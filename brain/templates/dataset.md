---
title: "{{title}}"
type: dataset
tags: [note, security, ai]
aliases: []
url: https://example.com
publisher: Who published it
license: Exact licence name, or "unknown"
size: e.g. 18 MB, 14,000 rows
format: e.g. CSV, JSONL, Parquet
verdict: undecided
use: none
local_path: training/data/raw/{{title}}/
created: {{date}}
updated: {{date}}
status: seed
---

# {{title}}

**One sentence on what this dataset is.**

## What it is

Who made it, when, and what one record looks like in plain words.

## Schema

| Column | What it holds | Example |
| --- | --- | --- |
| | | |

## Size, format and licence

- Size and row count:
- Files and format:
- Licence and terms: can I train on it? Can I share a model trained on it?

## Provenance and quality

Where the data came from (real incidents, research, scraped, synthetic or LLM-generated),
and what a spot-check of about 50 random rows showed: duplicates, errors, made-up details.

## Fit for this project

How directly it serves the goal: breaching a running app and proving it. Is it task-shaped
(code to bug, tool output to next call, finding to fix) or textbook-shaped (facts and
descriptions)? Which roadmap milestone could use it?

## Verdict

- **Verdict:** train | eval | reference | reject | undecided
- **Use:** what exactly it's for (e.g. "SFT for triage", "RAG knowledge only", "benchmark")
- **Why:** one or two sentences

## How it enters the pipeline

The steps to turn it into chat-format examples for `training/prepare_dataset.py`, or how
it's used if not for training. Raw files go in `training/data/raw/<slug>/` (kept off GitHub).

## Open questions

-

## Connections

- [[datasets]]: the catalog of every dataset evaluated
