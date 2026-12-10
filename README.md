# AI Security Lab

> **Reviewing this project?** Start with the [project overview](docs/OVERVIEW.md): the architecture,
> how a breach is proven, and where it stands.

A free, local AI security tester for **your own** projects. An open-weight model that you
run (and later fine-tune) on your own PC drives real security tools inside a locked-down
sandbox. It finds weaknesses, proves them and suggests fixes, so you can fix them before a
real attacker finds them.

> **Only test systems you own or have written permission to test.** The lab enforces this
> with a scope file and an isolated network, but you are responsible for what you put in scope.

New to this? Read [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md) first. Ready to set it up on
your HOME PC? Follow [docs/HOME_PC_SETUP.md](docs/HOME_PC_SETUP.md) step by step. Only have an
ordinary laptop? [docs/LAPTOP_SETUP.md](docs/LAPTOP_SETUP.md) runs the whole lab with a tiny
model. Picking or swapping the model: [docs/MODEL_SETUP.md](docs/MODEL_SETUP.md). Choosing training
data? See [docs/DATASETS.md](docs/DATASETS.md). Want to attack a project that isn't one of your
current ones? See [docs/ADD_A_PROJECT.md](docs/ADD_A_PROJECT.md).

## What's in here

| Folder / file | What it is |
| --- | --- |
| `docker-compose.yml` | The sandbox: practice targets, the model server and the toolbox, on an internal network with no internet |
| `docker-compose.gpu.yml` | Add-on that lets the model server use your NVIDIA GPU |
| `scope.yaml` | The list of what the AI may touch. Everything else is refused |
| `model.yaml` | The one setting that picks the AI model. Change `name:` to swap models |
| `agent/` | The AI agent: scope guard, audit log, tools, and the think-act loop |
| `toolbox/Dockerfile` | The sandbox container with nmap, nuclei, sqlmap and semgrep |
| `code/` | Put read-only copies of your own projects here for code scanning |
| `eval/` | Benchmark: scores a run against known bugs, so you can tell if training helped |
| `training/` | Dataset builder and QLoRA fine-tuning script (runs on the HOME PC) |
| `.github/workflows/` | Free scanners and tests on every push, plus a PR description check; together the merge gate (copy `security-scans.yml` into your other projects) |
| `scripts/check_hardware.py` | Looks at your PC and suggests a model that will run on it |
| `scripts/check_isolation.py` | Proves the sandbox cannot reach the internet, and that proof scripts can only go through the scope proxy |
| `ui/` | The interface (M7): arena, circular menu and game windows. Runs the real agent when the bridge is running (`docker compose exec toolbox python -m agent.ui_bridge`), sample data otherwise. `cd ui && npm install && npm run dev`; see [docs/DESIGN_PIPELINE.md](docs/DESIGN_PIPELINE.md) |
| `tests/` | Tests for the safety layer (run anywhere) |
| `brain/` | The second brain: notes, ideas and work logs. Open it in Obsidian for the graph: see [docs/SECOND_BRAIN.md](docs/SECOND_BRAIN.md) |
| `CLAUDE.md` | What every Claude Code session reads first, so it already knows the project |

## Quick start (on the HOME PC)

```bash
git clone https://github.com/AdminoBratt/AI-security-lab.git
cd AI-security-lab

# 1. Start the sandbox (drop the -f docker-compose.gpu.yml part if you have no NVIDIA GPU)
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build

# 2. Check that the sandbox is sealed
python scripts/check_isolation.py

# 3. Pick a model sized for your PC (writes it into model.yaml), then download it
python scripts/check_hardware.py --write
docker compose exec ollama ollama pull qwen3:8b      # the name the check suggested

# 4. Run the agent against the practice apps
docker compose exec toolbox python -m agent
#    ...or with a smaller bag of tools for one job (delete lines in the file to remove tools)
docker compose exec toolbox python -m agent --loadout loadouts/web-breach.yaml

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

These are approximate; `python scripts/check_hardware.py` works it out for your PC, and
[docs/MODEL_SETUP.md](docs/MODEL_SETUP.md) explains how to swap. Start small even on a big GPU: training runs are faster, so you learn
the whole pipeline quicker.

## The plan, milestone by milestone

The roadmap, with the live status of every milestone, is in
[brain/maps/roadmap.md](brain/maps/roadmap.md). It's updated as the work moves.

## Running the tests

```bash
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q
```
