---
title: Cybersecurity Honeypot Attacks (Kaggle)
type: dataset
tags: [note, security, ai]
aliases: [dionaea honeypot dataset, startingsecurity honeypot]
url: https://www.kaggle.com/datasets/startingsecurity/cybersecurity-honeypot-attacks
publisher: Starting Security (Kaggle)
license: CC BY 4.0
size: 2 MB, about 27,574 connections
format: not listed (7 columns)
verdict: reject
use: none for this project
local_path: training/data/raw/cybersecurity-honeypot-attacks-kaggle/
created: 2026-11-27
updated: 2026-11-27
status: seed
---

# Cybersecurity Honeypot Attacks (Kaggle)

**About one day of connection records from a single decoy server on AWS: who connected, from where, on which port and protocol.**

## What it is

A Kaggle dataset titled "Cybersecurity Honeypot Attacks" (subtitle: "Real Cyber Attack Data"),
published once, on 2022-05-09. It was collected from a Dionaea honeypot (a decoy server built
to attract attackers) in AWS's North California region between 7 and 8 May 2022. It records
27,574 connections. The author notes that many come from mass scanners and security researchers.

Think of it as a doorbell camera log: it shows who knocked and when, but not what they tried
once inside.

## Schema

The seven fields named in the description (types and examples weren't published):

| Column | What it holds | Example |
| --- | --- | --- |
| Protocol | Service that was hit | smbd |
| Transport | Network transport | tcp |
| Type | Not explained on the page | |
| dst_port | Port on the honeypot | |
| src_ip | Attacker's IP address | |
| src_port | Attacker's port | |
| timestamp | When it happened | |

## Size, format and licence

- Size and row count: 2 MB in total; 27,574 connections, per the description.
- Files and format: not listed on the page.
- Licence and terms: **CC BY 4.0**. You may train on it if you credit the author.

## Provenance and quality

**Real, but thin.** It's genuine honeypot data from named software (Dionaea) at a stated place
and time, which is better than most Kaggle sets. But it covers only one sensor for about one
day, from 2022, with no update since. Most of the traffic is automated scanning.

## Fit for this project

**None.**

- It has **no attack content**. There are no commands, HTTP requests, payloads or login
  attempts, only "something connected to port X". The agent can't learn how to break in from that.
- The traffic is mostly **SMB and similar network services** hit by bots, not attacks on web
  apps, which are what my projects are.
- It's **not task-shaped** and **can't be a benchmark**: there's no target and no success to check.
- At best it's an exercise for charts and time-series analysis, which is what its tags suggest.

## Verdict

- **Verdict:** `reject`
- **Use:** none for this project
- **Why:** connection metadata from one day on one decoy server; no attack steps or payloads,
  and nothing about web apps.

## How it enters the pipeline

It doesn't. If real attacker behaviour is ever wanted, a honeypot that logs full web requests
or shell commands would be the thing to look for. Even then, the lab's own attack transcripts
are better training data.

## Open questions

- None for now.

## Connections

- [[datasets]]: the catalog this card belongs to
- [[cybersecurity-threat-detection-kaggle]]: also network-traffic data rejected for the same reason
