# AI Security Lab

A free, local AI security tester for **your own** projects. An open-weight model that you
run (and later fine-tune) on your own PC drives real security tools inside a locked-down
sandbox. It finds weaknesses, proves them and suggests fixes, so you can fix them before a
real attacker finds them.

> **Only test systems you own or have written permission to test.** The lab enforces this
> with a scope file and an isolated network, but you are responsible for what you put in scope.

New to this? Read [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md) first. Ready to set it up on
your GPU PC? Follow [docs/GPU_PC_SETUP.md](docs/GPU_PC_SETUP.md) step by step. Choosing training
data? See [docs/DATASETS.md](docs/DATASETS.md). Want to attack a project that isn't one of your
current ones? See [docs/ADD_A_PROJECT.md](docs/ADD_A_PROJECT.md).

## What's in here

| Folder / file | What it is |
| --- | --- |
| `docker-compose.yml` | The sandbox: practice targets, the model server and the toolbox, on an internal network with no internet |
| `docker-compose.gpu.yml` | Add-on that lets the model server use your NVIDIA GPU |
| `scope.yaml` | The list of what the AI may touch. Everything else is refused |
| `agent/` | The AI agent: scope guard, audit log, tools, and the think-act loop |
| `toolbox/Dockerfile` | The sandbox container with nmap, nuclei, sqlmap and semgrep |
| `code/` | Put read-only copies of your own projects here for code scanning |
| `eval/` | Benchmark: scores a run against known bugs, so you can tell if training helped |
| `training/` | Dataset builder and QLoRA fine-tuning script (runs on the GPU PC) |
| `.github/workflows/` | Free scanners on every push (copy `security-scans.yml` into your other projects) |
| `scripts/check_isolation.sh` | Proves the sandbox cannot reach the internet |
| `tests/` | Tests for the safety layer (run anywhere) |
| `brain/` | The second brain: notes, ideas and work logs. Open it in Obsidian for the graph: see [docs/SECOND_BRAIN.md](docs/SECOND_BRAIN.md) |
| `CLAUDE.md` | What every Claude Code session reads first, so it already knows the project |

## Quick start (on the GPU PC)

```bash
git clone https://github.com/AdminoBratt/AI-security-lab.git
cd AI-security-lab

# 1. Start the sandbox (drop the -f docker-compose.gpu.yml part if you have no NVIDIA GPU)
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build

# 2. Check that the sandbox is sealed
bash scripts/check_isolation.sh

# 3. Download a base model sized for your GPU (see the table below)
docker compose exec ollama ollama pull qwen3:8b

# 4. Run the agent against the practice apps
docker compose exec toolbox python -m agent

# 5. Score the run
docker compose exec toolbox python eval/score.py runs/<run-id>/findings.json eval/juice_shop_expected.yaml --label base-qwen3-8b
```

Reports land in `reports/`, and full logs of every step in `runs/<run-id>/`. Both folders stay
on your PC and are never pushed to GitHub.

## Which model for your GPU

| GPU memory (VRAM) | Run (inference) | Fine-tune with QLoRA | Try first |
| --- | --- | --- | --- |
| None (CPU only) | 3B to 8B, slow | Not practical | `qwen3:4b` |
| 8 GB | up to 8B | 7B to 8B | `qwen3:8b` |
| 12 to 16 GB | up to 14B | up to 14B | `qwen3:14b` |
| 24 GB | up to 32B | up to about 32B | `qwen3:32b` |
| 48 GB+ | up to 70B | up to about 70B | a 70B class model |

These are approximate. Start small even on a big GPU: training runs are faster, so you learn
the whole pipeline quicker.

## The plan, milestone by milestone

| Milestone | What you do | Status |
| --- | --- | --- |
| M0 Foundation | Sandbox, scope file, practice apps, local model | Built here, start it on your PC |
| M1 Scanners in CI | `security-scans.yml` on every push | Built here, copy to your projects |
| M2 Agent on base model | `python -m agent` | Built here, run on your PC |
| M3 Benchmark | `eval/score.py` before any training | Built here, record your baseline |
| M4 Dataset | `training/prepare_dataset.py` | Built here, add data on your PC |
| M5 Fine-tune | `training/train_qlora.py` | Built here, needs the GPU |
| M6 Attack and fix loop | Fix PRs and re-tests | Next |
| M7 Dashboard | Web interface | Later |

## Running the tests

```bash
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q
```
