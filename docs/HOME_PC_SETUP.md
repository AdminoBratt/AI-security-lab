# Setting up the HOME PC, step by step

Everything below happens on the HOME PC, the machine that does the heavy work (it was called the
GPU PC until 2026-12-07). Steps marked **(once)** are
only needed the first time.

## 1. Install the basics (once)

This PC has an **AMD Radeon RX 5700**, and the lab doesn't use it: the GPU setup here
(`docker-compose.gpu.yml`, the Unsloth trainer) needs an NVIDIA card, and AMD's own route (ROCm)
doesn't support the RX 5700. So **everything runs on the processor (CPU)**. That works, just
slowly. No graphics driver steps are needed.

1. Install WSL2 (Linux inside Windows): open PowerShell as administrator and run
   `wsl --install`, then restart.
2. Install [Docker Desktop](https://www.docker.com/products/docker-desktop/). In its settings,
   enable **Use the WSL 2 based engine**.
3. Install [Git](https://git-scm.com/download/win), or use `git` inside the Ubuntu terminal.

**Memory.** Docker lives inside WSL2, which gets only half your RAM by default: about 8 GB of
this PC's 16 GB. That fits a small model such as `qwen3:4b`; `qwen3:8b` ran out of memory and
crashed the whole sandbox. Optional, only if you want a bigger model later, give Docker more
in PowerShell, then restart Docker Desktop:

```powershell
"[wsl2]`nmemory=12GB" | Out-File -Encoding ascii $HOME\.wslconfig
wsl --shutdown
```

## 2. Get the lab (once)

In the Ubuntu (WSL) terminal or Linux terminal:

```bash
git clone https://github.com/AdminoBratt/AI-security-lab.git
cd AI-security-lab
```

Later, to get updates: `git pull`.

## 3. Start the sandbox

```bash
docker compose up -d --build
```

The first build downloads the tools and takes several minutes. Then:

```bash
python scripts/check_isolation.py
```

Every line should start with `OK`. If you see `DANGER`, stop and ask for help before going on.

Open [http://localhost:3000](http://localhost:3000) in your browser: that's OWASP Juice Shop,
the practice app the AI will attack. DVWA is at [http://localhost:8081](http://localhost:8081)
(first visit: click "Create / Reset Database", then log in as `admin` / `password`).

## 4. Download a model

```bash
python scripts/check_hardware.py --write              # suggests a model that fits, saves it in model.yaml
docker compose exec ollama ollama pull qwen3:4b       # the name the check suggested
docker compose exec ollama ollama run qwen3:4b "Say hello"
```

To use another model, change `name:` in `model.yaml` (details in [MODEL_SETUP.md](MODEL_SETUP.md)).

## 5. First agent run (milestone M2)

```bash
docker compose exec toolbox python -m agent
```

You'll see each step it takes. When it wants to run a risky test (SQL injection), it asks
`Allow this action? [y/N]`. In the practice lab it's fine to say `y`.

When it finishes, read the report it names in `reports/`.

## 6. Record your baseline (milestone M3)

```bash
docker compose exec toolbox python eval/score.py runs/<run-id>/findings.json eval/juice_shop_expected.yaml --label base-qwen3-4b
```

Do 3 runs and note the average recall. Results are saved in `eval/history.csv`.

## 7. Build a dataset (milestone M4)

> **Do this after adding attack tools, not straight after the baseline.** The route is agent first,
> training second ([roadmap strategy](../brain/maps/roadmap.md#strategy-agent-first-training-data-comes-out-of-the-loop)):
> the training data is the agent's own runs that **proved a breach**. The dataset builder picks them
> automatically from each run's scoreboard proof; flagged-only findings never count.
> Public datasets are an optional warm-up.

1. Nothing to mark: runs whose scoreboard proof shows a newly solved challenge are used, the rest skipped.
2. Add hand-written examples to a JSONL file like `training/examples/seed_tasks.jsonl`.
3. Optional: download a public vulnerable/fixed code dataset such as CVEfixes or PrimeVul and
   convert it to lines of `{"language", "cwe", "code_before", "code_after"}`.
4. Build:

```bash
python3 training/prepare_dataset.py --runs runs --tasks training/examples/seed_tasks.jsonl --out training/data
```

For the proof of concept a handful of examples is enough; a serious training run wants a few thousand.

## 8. Fine-tune (milestone M5)

**On this PC: train on the CPU.** Slow, but it works on any PC and proves the loop end to end. Keep the model small (0.6B to 1.7B):

```bash
python -m venv .venv && .venv\Scripts\activate      # Windows; on Linux: source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r training/requirements-cpu.txt
python training/train_cpu.py --base Qwen/Qwen3-0.6B --data training/data --out training/outputs/poc-v1 --merge
```

It prints the loss after every example (it should drift down) and saves the adapter in
`training/outputs/poc-v1/adapter` and the merged model in `.../merged`. Load it with route A in
`training/Modelfile.example`.

**Optional, for later: an NVIDIA GPU (for example a rented cloud GPU).** Only if you want to train
seriously. Training runs outside Docker, directly on the GPU (in WSL or Linux):

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r training/requirements.txt
python training/train_qlora.py --base unsloth/Qwen3-8B-unsloth-bnb-4bit --data training/data --out training/outputs/sec-qwen3-8b-v1
```

If the install or a call fails, check the current [Unsloth docs](https://docs.unsloth.ai);
that library changes often.

## 9. Use your trained model and score it again

```bash
cp training/Modelfile.example training/outputs/poc-v1/merged/Modelfile
# change the FROM line to:  FROM .
docker compose exec ollama ollama create poc-v1 -f /models/poc-v1/merged/Modelfile
# set  name: poc-v1  in model.yaml  (a model from train_qlora.py: route B in training/Modelfile.example)
docker compose exec toolbox python -m agent
docker compose exec toolbox python eval/score.py runs/<run-id>/findings.json eval/juice_shop_expected.yaml --label sec-v1
```

Keep the new model only if it beats your baseline.

## 10. Test one of your own projects

1. Copy its code into `code/`: `git clone https://github.com/you/your-app code/your-app`
2. Run a **staging copy** of it as another service in `docker-compose.yml`, on the `lab`
   network only (ask for help with this step the first time).
3. Add it to `scope.yaml` under `targets`, with its service name and port.
4. Run the agent with a task: `docker compose exec toolbox python -m agent --task "Assess your-app"`.

Never put your live production site in `scope.yaml`.
