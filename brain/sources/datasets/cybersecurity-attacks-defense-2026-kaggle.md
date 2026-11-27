---
title: Cybersecurity Attacks & Defense Dataset 2026 (Kaggle)
type: dataset
tags: [note, security, ai]
aliases: [ai cybersecurity threat dataset 2026, chuneeb threat intel dataset]
url: https://www.kaggle.com/datasets/chuneeb/ai-cybersecurity-threat-dataset-2026
publisher: Uneeb Zulfiqar (Kaggle)
license: "CC0: Public Domain"
size: 2.5 MB, 4,312 rows across 4 files
format: 4 tables (file names and format not listed)
verdict: reference
use: CVE part only, as a lookup list of actively exploited bugs; better to pull CISA KEV directly
local_path: training/data/raw/cybersecurity-attacks-defense-2026-kaggle/
created: 2026-11-27
updated: 2026-11-27
status: seed
---

# Cybersecurity Attacks & Defense Dataset 2026 (Kaggle)

**A small snapshot of public threat intelligence: threat reports, actively exploited CVEs, and lists of malicious domains and IPs.**

## What it is

A Kaggle dataset titled "Cybersecurity Attacks & Defense Dataset 2026" (subtitle: "Real-world
threat intel: IPs, domains, CVEs & OTX pulses"). It was published once, on 2026-05-01. The
author says they collected it from AlienVault OTX, the CISA Known Exploited Vulnerabilities
(KEV) catalog and NVD, then cleaned it. It has four parts:

- **OTX threat reports** (2,365 rows): malware families, targeted countries, techniques and
  attacker groups, from AlienVault's researcher network.
- **CVE vulnerabilities** (1,585 rows): actively exploited bugs from 2024 to 2026, with CVSS
  scores, affected vendor and product, and patch status.
- **Malicious domains** (162 rows): flagged for phishing, command-and-control or malware.
- **Malicious IPs** (200 rows): reported for scanning, brute force, botnets or data theft.

Think of it as a newspaper clipping of "who's attacking whom out there". It's about attacks on
the internet at large, not about how to break into a specific app.

## Schema

Column names weren't published. These are the fields the description mentions for each part:

| Part | Fields mentioned | Example |
| --- | --- | --- |
| OTX threat reports | malware family, targeted countries, attack techniques, adversary group | |
| CVE vulnerabilities | CVE ID, CVSS score, vendor, product, patch status | |
| Malicious domains | domain, registrar, country, first seen, last seen, category | |
| Malicious IPs | IP, ASN, country, reputation score, category | |

Some fields hold "Unknown" on purpose, per the author.

## Size, format and licence

- Size and row count: 2.5 MB in total; 4,312 rows across 4 files (the author's counts).
- Files and format: file names and format aren't listed on the page.
- Licence and terms: **CC0, public domain**. No limits on use.

## Provenance and quality

**Probably real, but second-hand.** The author says it's collected from real sources (OTX,
CISA KEV, NVD) and not synthetic, which is believable because those sources are public. But
there's no collection script or date range, it was published once and never updated, and it's
already about seven months old. Threat intel goes stale fast: IP and domain lists are mostly
out of date within weeks.

## Fit for this project

**Low.**

- The **IP and domain lists don't apply.** The lab attacks my own apps; it never needs to know
  which internet addresses are malicious.
- The **OTX reports** describe campaigns against companies and countries, not how to break a web
  app, so they don't serve the breach focus.
- The **CVE part is the only useful bit**: a list of bugs attackers are known to exploit right
  now. That helps the agent rank findings ("this library version is on the exploited list, so
  it's urgent"). But the original CISA KEV catalog is free, official and updated every few days,
  so a stale copy of it is the worse choice.
- It's **not task-shaped** (no attack steps, tool calls or code) and **can't be a benchmark** (no
  target to attack).

## Verdict

- **Verdict:** `reference`
- **Use:** the CVE part only, as a lookup list of actively exploited bugs, and in practice better
  replaced by downloading the CISA KEV catalog directly when the knowledge layer is built.
- **Why:** real and freely licensed, but it's threat intel about the wider internet, not training
  data for breaching an app, and its one useful part has a better, fresher source.

## How it enters the pipeline

Not for training. When the agent's knowledge layer is built (roadmap "Knowledge (RAG)" row),
fetch the CISA KEV catalog from its official site instead and index it so the agent can check
whether a library version it finds is actively exploited. Only use this Kaggle copy if the
official feed can't be reached.

## Open questions

- None for now.

## Connections

- [[datasets]]: the catalog this card belongs to
- [[cybersecurity-attack-dataset-kaggle]]: the other `reference` set; that one describes how attacks work, this one lists who's being attacked
