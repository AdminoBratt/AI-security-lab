# Datasets for training the model

Every specific dataset evaluated so far has a card and a verdict in the brain's catalog,
[brain/maps/datasets.md](../brain/maps/datasets.md). This page is the general guide.

## Read this first: your goal changes what data matters

Your goal is to **breach a running system** the way a real attacker would (bypass login,
escalate privileges, read other users' data, chain small flaws into a full compromise). It is
**not** to flag every minor code smell.

That matters, because most famous "security datasets" teach the wrong thing for your goal:

- Datasets like **PrimeVul**, **CVEfixes** and **MoreFixes** are snippets of **vulnerable code
  next to its fix**. They teach a model to *recognize a risky line of code*. Useful, but that
  is code review, not breaking in. They are also mostly **C/C++**, while your projects are
  TypeScript, JavaScript, Python and C#.
- Breaching a running app is a **multi-step skill**: probe, form a hypothesis, send a payload,
  read the response, adjust, chain the next step. Almost no public dataset captures that.

So the single most valuable training data for *your* goal is **transcripts of successful
attack chains against running apps**, and you generate most of that yourself in the lab. Public
datasets play a supporting role: they sharpen code reading, tool-calling and defense writing.

A model learns to breach mainly from **doing it and seeing what worked**, not from reading code
diffs. Keep that order of priority in mind below.

## Your projects

From your GitHub, the apps you'd protect are web apps in **TypeScript / JavaScript** (Wedd,
WOW, Mahjong-counter, table-weaver), **Python** (RAG, RAG-2.0, Mahjong2.0) and **C#**
(World_Of_WordCraft). So weight data toward **web exploitation** (auth, access control,
injection, SSRF) in those languages, not toward C/C++ memory bugs.

## The shortlist, by what it teaches

Tiers are by how directly each one serves breaching a running web app. I verified these pages
on 2026-11-26; always re-check the current version and license before downloading.

### Tier 1 — attack behavior (most valuable)

| Source | What it is | Why it fits "breach the system" |
| --- | --- | --- |
| **Your own lab transcripts** | The agent's runs against Juice Shop, DVWA, crAPI and your staging apps, only the ones the scoreboard proved a breach in | Teaches your exact tools, your format, and real multi-step exploit chains. Nothing public beats it |
| **CTF / exploit writeups** | Step-by-step accounts of breaking web apps (e.g. curated from CTF archives, HackTricks) | Multi-step attacker reasoning in prose. Check each source's license before training on it |
| **Juice Shop challenge solutions** | The official list of what each challenge is and how it's solved | Turns the practice app into labeled "here's the breach" examples; also your benchmark |

### Tier 2 — web vulnerable/fixed pairs in your languages

| Source | Size / languages | License | Notes |
| --- | --- | --- | --- |
| **SecureCodePairs** (`ismailtasdelen/SecureCodePairs` on Hugging Face) | ~470 rows; Python, JS, **TS**, C#, Java, PHP…; each row has attack, impact, root cause, fix, CWE/OWASP | MIT | Small but exactly your shape and languages, with frameworks (Express, Next.js, Flask, Django). Origin not stated, so spot-check rows; a couple have inconsistent CWE/OWASP labels |
| **CyberNative Code_Vulnerability_Security_DPO** | 1K–10K preference pairs; Python, JS, C#, Java, C++… | Apache-2.0 | "Chosen = secure, rejected = vulnerable" pairs, good for reducing false positives. It's **LLM-generated**, not real-world, so treat as practice, not ground truth |
| **CVEfixes** (Zenodo v1.0.8) | 12,107 fix commits, 11,873 CVEs across 4,249 projects | CC-BY-4.0 | Real fixes, many languages. 12.7 GB SQL dump; you query it and keep only JS/TS/Python/C#. Best real-world pair source for your languages |

### Tier 3 — knowledge and supporting skills

| Source | What it adds | License |
| --- | --- | --- |
| **Trend Micro Primus-Instruct** | ~835 cybersecurity instruction examples (alert analysis, command analysis, Terraform fixes) | ODC-By (gated: accept terms on HF) |
| **xLAM function-calling-60k** (`Salesforce`) | 60k tool-calling examples | CC-BY-4.0 (gated) | mix in a little so training doesn't hurt the agent's tool-calling |
| **OWASP Top 10 / API Top 10, CWE, MITRE ATT&CK** | Correct names and defenses | open | better as **reference the agent looks up** (RAG) than as training data |

### Skip for your goal

- **PrimeVul**, **MegaVul** — excellent datasets, but C/C++ function classification. Only add if
  you later test C/C++.
- **CrossVul** — cross-language but old (2021) and thin documentation.

### Evaluation only (never train on these)

**CyberMetric**, **CTIBench**, **SecEval** — knowledge benchmarks. Use them to measure the
model, keep them out of training or your scores become meaningless.

## The plan in one paragraph

Start Tier 2 now: pull **CVEfixes**, filter to your languages, and add **SecureCodePairs** and
the **CyberNative DPO** set. That's enough to practice the whole training pipeline. Then the real
gains come from Tier 1: every good agent run and every "real vs. false alarm" judgment you make
becomes training data, and the model gets better at actually breaching your apps with each round.

*Sources checked 2026-11-26. Versions and licenses change; verify before you download.*
