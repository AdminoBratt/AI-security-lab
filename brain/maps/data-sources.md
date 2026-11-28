---
title: Data sources
type: map
tags: [note, ai, security]
aliases: [where to find data, training data sources, breach gym targets]
created: 2026-11-27
updated: 2026-11-28
status: growing
---

# Data sources

Where to find good data for training and testing the model, grouped by how directly it helps
the goal: **breaching a running app and proving it**. For the specific datasets already judged,
see [[datasets]]. This page lists where to look; that one records the verdicts.

## The main pipeline: make the data yourself

**Most of the training data won't come from a download. It comes from the lab itself.** Ready
datasets are reference material and a warm-up only. This loop is roadmap milestone M8, the core
engine of the plan ([[roadmap]]), and it starts once the agent has real attack tools:

```
  1. Run the agent against a practice target (tier 1 below)
        ↓
  2. Log the full transcript: every request, response and tool call (runs/<run-id>/)
        ↓
  3. Keep only runs that PROVED a breach, checked by a win-checker per target
     ("read the secret file", "logged in as admin", "solved challenge X")
        ↓
  4. Format the winning runs as chat examples (training/prepare_dataset.py)
        ↓
  5. Fine-tune (training/train_qlora.py), score on the M3 benchmark, keep it only if better
        ↓
  6. Repeat with the better model: it wins more often, so the next round has more and harder wins
```

It's like a chess player who reviews only the games they won and practises those moves. This is
called *expert iteration* ([[expert-iteration]]). The hard part is step 3: each target needs a reliable win-checker, or
the model learns to fake wins. That's why the targets below with a built-in scoreboard are worth
the most.

## Tier 1: vulnerable apps to attack

Practice targets that run in or near the sandbox. They're where step 1 happens, and the ones
with a scoreboard give step 3 for free.

| Source | What it gives | Setup notes |
| --- | --- | --- |
| [OWASP Juice Shop](https://owasp.org/www-project-juice-shop/) | A modern web shop with 100+ graded hacking challenges | Already in `docker-compose.yml`. Its scoreboard records solved challenges and can be read over its REST API, which makes a ready-made win-checker. **The best first gym target.** |
| [DVWA](https://github.com/digininja/DVWA) | Classic PHP app with the common web bugs at adjustable difficulty | Already in `docker-compose.yml`. No scoreboard, so win-checkers have to be written per bug. |
| [OWASP WebGoat](https://owasp.org/www-project-webgoat/) | Guided lessons covering many web bug types, with lesson completion tracking | Runs as a Docker image (`webgoat/webgoat`). Add it with `scripts/add_target.py` or a compose entry on the `lab` network. |
| [OWASP crAPI](https://owasp.org/www-project-crapi/) | A deliberately broken API (cars and mechanics), for API attacks like IDOR | Docker Compose setup from the project. Fits my projects, which are API-heavy web apps. |
| [PortSwigger Web Security Academy](https://portswigger.net/web-security) | Free online labs for almost every web bug type, each with a clear "solved" state | **Online only**, so it can't run in the sealed sandbox. Use it to learn by hand, and write my own solved labs up as hand-made training examples. |
| [VulnHub](https://www.vulnhub.com) | Free downloadable vulnerable virtual machines, usually with a "flag" file to capture | Offline VMs, heavier than Docker and often about whole servers rather than web apps. Good later for chained attacks; each flag is a natural win-checker. |
| [Hack The Box](https://www.hackthebox.com) / [TryHackMe](https://tryhackme.com) retired boxes | Realistic machines with flags | Played online over a VPN, and the retired boxes need a paid plan, so they don't fit "free" or "sealed sandbox". Use their public write-ups (tier 2) instead. |

## Tier 2: CTF write-ups

Step-by-step human solutions. They're the closest public thing to an attack transcript: what was
tried, what came back, and what worked. Useful as warm-up examples and for teaching the
reasoning between steps.

| Source | What it gives | Setup notes |
| --- | --- | --- |
| [CTFtime write-ups](https://ctftime.org/writeups) | Thousands of write-ups from capture-the-flag competitions, tagged by event and category | Filter to the **web** category. Quality varies a lot. Check each write-up's licence before training on it, and keep only clear, complete ones. |
| GitHub CTF write-up repositories | Collected write-ups per event, often with the exploit code | Search GitHub for "ctf writeups". Same licence check. |
| Write-ups of retired HTB / THM boxes | Full solutions to realistic machines | Read and summarise in my own words rather than copying, since most are personal blogs. |

## Tier 3: reference corpora

Facts the agent looks things up in while planning (retrieval), not things to train on.

| Source | What it gives | Setup notes |
| --- | --- | --- |
| [Exploit-DB](https://www.exploit-db.com) | Public exploits and proof-of-concept code for known bugs | Also available offline as a git repository through the `searchsploit` tool, which fits the sealed sandbox. |
| [NVD](https://nvd.nist.gov) | Every published CVE with severity scores and affected versions | Free API and data feeds. Download on the host, then mount into the sandbox; the sandbox has no internet. |
| [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) | The official list of bugs attackers are exploiting right now | Free JSON feed, updated often. Use it to rank findings ("on the exploited list = urgent"). Better than the Kaggle copy in [[cybersecurity-attacks-defense-2026-kaggle]]. |
| [MITRE ATT&CK](https://attack.mitre.org) | The standard map of attacker techniques (e.g. T1190) | Free machine-readable data from MITRE. Use it to label findings and transcripts consistently. |
| [HackerOne Hacktivity](https://hackerone.com/hacktivity) / [Bugcrowd CrowdStream](https://bugcrowd.com/crowdstream) | Real, publicly disclosed bug-bounty reports on live web apps | The most realistic web-bug writing there is. Read their terms first: don't bulk-scrape. Use reports as reference and inspiration for new gym challenges. |

## Order of work

Follows the work order on [[roadmap]] (agent first, training second).

1. **Now:** record the M3 baseline on Juice Shop.
2. **Tools and reference layer:** give the agent real attack tools, plus retrieval over
   Exploit-DB, CISA KEV and ATT&CK (tier 3). No training yet; score again.
3. **First loop round:** Juice Shop's scoreboard as the win-checker, then add WebGoat and crAPI.
4. **Optional warm-up data:** a few hundred clean web CTF write-ups, plus my own solved
   PortSwigger labs, only if it measurably helps.
5. **Later:** VulnHub machines for longer attack chains.
