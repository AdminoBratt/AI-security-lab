# Setting up the sandbox on a weak laptop (no target app yet)

This gets the whole lab running on an ordinary Windows laptop (tested against the plan for an
8 GB RAM, no-graphics-card machine), with a tiny model and **no practice app to attack yet**.
The point is to prove every piece works end to end: the sandbox walls, the model, the agent,
the scope guard and the logs. Later you swap in a bigger model on the HOME PC by editing one
line, and add targets when you're ready.

A **sandbox** is a sealed room for the AI: it can only talk to things inside the room, and the
room has no door to the internet. Here the room is a Docker network.

Run every command below in **PowerShell** (Start menu, type "PowerShell"). Steps marked
**(once)** are only needed the first time.

## 1. Check the tools you need (once)

```powershell
docker --version
git --version
python --version
```

- Docker: you have it. Open Docker Desktop and check **Settings > General > Use the WSL 2
  based engine** is ticked.
- Git missing? `winget install Git.Git`, then close and reopen PowerShell.
- Python missing (or it opens the Microsoft Store)? `winget install Python.Python.3.12`, then
  reopen PowerShell. If `python` still doesn't work, use `py` instead in the commands below.

## 2. Get the lab (once)

```powershell
cd $HOME
git clone https://github.com/AdminoBratt/AI-security-lab.git
cd AI-security-lab
```

The repo is private, so a GitHub sign-in window pops up the first time. Later, to get updates:
`git pull`.

## 3. Give Docker enough memory (once)

On Windows, Docker lives inside a small Linux helper (WSL2) that gets only half your RAM by
default: about 4 GB on an 8 GB laptop, which is tight. Give it 5 GB and leave 3 GB for Windows:

```powershell
"[wsl2]`nmemory=5GB" | Out-File -Encoding ascii $HOME\.wslconfig
wsl --shutdown
```

Then quit and restart Docker Desktop. Close the browser and other heavy programs while the lab
runs.

## 4. Ask what model fits, and save it (once per computer)

```powershell
python scripts\check_hardware.py --write
```

It explains what it found, lists the models that fit, and writes the suggestion into
`model.yaml`. On the 8 GB laptop expect `qwen3:1.7b` (or `qwen3:4b` once Docker has 5 GB).
More on this file in [MODEL_SETUP.md](MODEL_SETUP.md).

## 5. Start the sandbox without targets

Start only the model server and the toolbox (the sealed container the agent and its tools run
in), not the practice apps:

```powershell
docker compose up -d --build ollama toolbox
```

The first build downloads the attack tools and takes 5 to 15 minutes. Later starts take
seconds. Check both are running:

```powershell
docker compose ps
```

## 6. Prove the walls hold

```powershell
python scripts\check_isolation.py
```

You want `OK` on every line (the practice apps show `SKIP` because they aren't started). If you
see `DANGER`, stop: the sandbox can reach the internet, and the agent must not run.

## 7. Download the model and say hello

Use the name the hardware check suggested:

```powershell
docker compose exec ollama ollama pull qwen3:1.7b
docker compose exec ollama ollama run qwen3:1.7b "Say hello in one sentence"
```

The first answer takes a while as the model loads; the laptop's fan will spin up. That's normal.

## 8. Run the whole loop once

With no target running, give the agent a small task that exercises both locks:

```powershell
docker compose exec toolbox python -m agent --auto-deny --task "Send one HTTP request to http://example.com/ and one to http://juice-shop:3000/. Then write a two-line summary of what happened and stop."
```

What you should see:

1. The first line names the model from `model.yaml`.
2. The request to `example.com` comes back **REFUSED**: the scope guard (the bouncer with the
   guest list) blocked it, because it isn't yours.
3. The request to `juice-shop` fails to connect: it's allowed, but the app isn't started.
4. A summary, then `Done.` with the paths of the report and the audit log in `runs\`.

`--auto-deny` says no to anything risky without asking. A small model on a CPU is slow and
sometimes clumsy (it may skip a step or ramble); that's fine for now. The goal is proving the
plumbing, not the brain.

## 9. Stop it when you're done

```powershell
docker compose stop        # pause; start again with: docker compose start ollama toolbox
docker compose down        # remove the containers; downloaded models are kept
```

## If something goes wrong

- **The laptop lags badly.** Close the browser and VS Code, and use the smallest model that
  still makes tool calls: set `name: qwen3:0.6b` in `model.yaml` and pull that instead (0.5 GB).
  It only proves the plumbing; its summaries can be wrong, so trust the audit log in `runs\`.
- **`ports are not available ... 127.0.0.1:11434` when starting `ollama`.** Something else holds
  the port, often an old Windows port-forwarding rule. Check with
  `netsh interface portproxy show all`; if it lists port 11434, remove it in an administrator
  PowerShell: `netsh interface portproxy delete v4tov4 listenaddress=0.0.0.0 listenport=11434`.
  A Windows install of Ollama uses the same port, so quit it from the system tray too.

## Next

- **Add a practice target** when you want the agent to actually break in: `docker compose up -d
  juice-shop` starts OWASP Juice Shop (a deliberately vulnerable shop) inside the sandbox, at
  [http://localhost:3000](http://localhost:3000). It uses about 300 MB of memory.
- **Swap to a bigger model on the HOME PC**: run the hardware check there, follow
  [HOME_PC_SETUP.md](HOME_PC_SETUP.md), and nothing else changes.
