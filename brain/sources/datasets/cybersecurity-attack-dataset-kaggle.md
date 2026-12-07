---
title: Cybersecurity Attack Dataset (Kaggle)
type: dataset
tags: [note, security, ai]
aliases: [cybersecurity attack and defence dataset, tannubarot dataset]
url: https://www.kaggle.com/datasets/tannubarot/cybersecurity-attack-and-defence-dataset
publisher: Tannu Barot (Kaggle); v2 by Savani Dhruv
license: MIT
size: 18.3 MB, about 14,134 rows
format: unknown (not listed on the page; probably CSV)
verdict: reference
use: retrieval knowledge; maybe a small Q&A slice after a spot-check
local_path: training/data/raw/cybersecurity-attack-dataset-kaggle/
created: 2026-11-27
updated: 2026-11-27
status: seed
---

# Cybersecurity Attack Dataset (Kaggle)

**About 14,000 written descriptions of attack scenarios, each with its steps, tools, MITRE ATT&CK technique, how to detect it and how to fix it.**

## What it is

A Kaggle dataset titled "Cybersecurity Attack Dataset" (subtitle: "Uncover zero-day exploits,
lateral moves, and AI-driven attack blueprints"). Version 1 was published 2025-07-22 and
version 2 on 2025-07-23. Each row is one attack scenario written as text, e.g. "Authentication
Bypass via SQL Injection" with the MITRE technique `T1190`. It spans 26 domains, from AI/ML
security to zero-day research and fuzzing. The page says it's for "educational and research
purposes only" and contains no personal data.

Think of it as a big encyclopedia of attack recipes: useful to look things up in, but it's
reading about attacks, not practice doing them.

## Schema

From the page's description (column types weren't listed, and the page says both 15 and 16
columns; only these 15 are named):

| Column | What it holds | Example |
| --- | --- | --- |
| ID | Row number | 1 |
| Title | Name of the scenario | Authentication Bypass via SQL Injection |
| Category | Domain it belongs to | (one of 26 domains) |
| Attack Type | Kind of attack | |
| Scenario Description | The situation in prose | |
| Tools Used | Tools an attacker would use | |
| Attack Steps | Step-by-step attack, in prose | |
| Target Type | What's attacked | |
| Vulnerability | The weakness exploited | |
| MITRE Technique | ATT&CK technique ID | T1190 |
| Impact | What the attacker gains | |
| Detection Method | How a defender spots it | |
| Solution | How to fix or prevent it | |
| Tags | Keywords | SQLi, WebSecurity, SatelliteSpoofing |
| Source | Where the info came from | OWASP, MITRE ATT&CK, Space-ISAC |

## Size, format and licence

- Size and row count: 18.3 MB in total; the description says 14,134 rows.
- Files and format: not listed on the page (the file list came back empty). Check after download.
- Licence and terms: **MIT**, which allows training on it and sharing a model trained on it.
  The "educational and research purposes only" note on the page is a request, not a licence term.

## Provenance and quality

**Unknown, and that's the main concern.** The page doesn't say how the rows were made. 14,000
neatly structured scenarios across 26 domains (including satellite spoofing), uploaded by one
person over two days, is the pattern of LLM-generated data. The "Source" column names OWASP and
MITRE, but not per row. If it was written by an AI, some steps, tool names or MITRE mappings may
be wrong, and training on mistakes teaches mistakes.

Spot-check needed: read about 50 random rows, check the MITRE IDs against attack.mitre.org,
and look for repeated or templated wording.

## Fit for this project

**Low for training, medium as reference.**

- It's **textbook-shaped**: prose descriptions of attacks, not records of doing them. There are
  no real requests and responses, tool calls, code or proven breaches. The base model already
  knows most of this kind of material.
- It doesn't serve the **breach focus** directly: nothing in it proves an attack worked.
- It **can't be a benchmark**: there's no running target or machine-checkable win condition.
- Where it helps: looking up attack ideas, MITRE mappings, detection and fix suggestions while
  the agent plans, which is retrieval ("look it up"), not training ("learn it by heart").

## Verdict

- **Verdict:** `reference`
- **Use:** a lookup knowledge base for the agent (the roadmap's "Knowledge (RAG)" layer), and
  possibly a small (≤ 500 example) Q&A slice like "attack steps → MITRE technique and
  detection", but only if the spot-check comes back clean.
- **Why:** MIT licence and broad coverage make it handy to look things up in, but unknown origin
  and no proven attacks make it weak training data for breaching.

## How it enters the pipeline

1. Download into `training/data/raw/cybersecurity-attack-dataset-kaggle/` on the HOME PC (never
   pushed to GitHub).
2. Spot-check 50 rows; record the result in this card and update the verdict.
3. If it stays `reference`: index the Title, Attack Steps, Detection Method and Solution columns
   for retrieval when the knowledge layer is built.
4. If a Q&A slice is approved: turn chosen rows into chat examples and pass them to
   `training/prepare_dataset.py` as hand-written examples, at most a few percent of the training mix.

## Open questions

- How were the rows created? (Could ask the author on Kaggle.)
- Is it 15 or 16 columns, and what's the unnamed one?
- Does the spot-check hold up?

## Connections

- [[datasets]]: the catalog this card belongs to
- [[roadmap]]: the "Knowledge (RAG)" row in the tools table is where this would plug in
