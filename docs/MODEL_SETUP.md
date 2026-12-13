# Picking and swapping the model

The agent is the tester; the **model** is its brain. You can swap the brain for any open-weight
model your computer can run, by changing **one line in one file**: [`model.yaml`](../model.yaml)
at the top of the repo. Think of it like the channel setting on a TV: the TV (the agent, the
tools, the sandbox) stays the same, you just change what it's tuned to.

## 1. Ask the hardware check what fits

From the repo folder, in any terminal (PowerShell on Windows):

```bash
python scripts/check_hardware.py
```

It looks at three things and explains each one:

- **RAM**, the computer's working memory. With no graphics card, the model has to fit here.
- **CPU**, the processor. It can run a model, just slowly.
- **GPU and VRAM**, the graphics card and its own memory. A model that fits in VRAM runs many
  times faster. Graphics built into the processor (like Intel Iris Xe) share the normal RAM, and
  the model server can't use them, so the check treats them as "no graphics card".

Then it lists the models that fit, marks one as suggested, and prints the two lines to put in
`model.yaml`. To have it write them for you:

```bash
python scripts/check_hardware.py --write
```

On Windows, Docker runs inside a small Linux helper (WSL2) that only gets half your RAM unless
you say otherwise. The check knows this, reads your `.wslconfig` if you have one, and tells you
how to give Docker more.

## 2. Download the model

The model server (Ollama) runs inside the sandbox. Download the suggested model into it:

```bash
docker compose exec ollama ollama pull qwen3:1.7b
docker compose exec ollama ollama run qwen3:1.7b "Say hello"
```

Use the name the check suggested. Models are stored in a Docker volume, so you only download
each one once.

## 3. Run the agent

```bash
docker compose exec toolbox python -m agent
```

The first line it prints names the model, so you can see the swap took effect. No restart is
needed after editing `model.yaml`: the agent reads it at the start of every run (the repo
folder is shared into the sandbox).

## What's in model.yaml

| Setting | What it means | Example |
| --- | --- | --- |
| `name` | The model's name on the server: the tag you pulled, or the name of your own fine-tuned model | `qwen3:1.7b`, `qwen3:8b`, `sec-model-v1` |
| `backend` | Which kind of server: `ollama` (the one in the sandbox) or `openai` (llama.cpp server, vLLM) | `ollama` |
| `base_url` | Where that server is. Inside the sandbox it's `http://ollama:11434` | `http://ollama:11434` |
| `context_size` | How much text the model keeps in mind at once, in tokens (about 3/4 of a word each). More remembers more of a run but needs more memory | `4096` on a laptop, `8192`+ on a GPU |
| `temperature` | 0 is careful and repeatable, 1 is more varied. Keep it low for testing | `0.2` |
| `timeout` | Seconds to wait for one answer. CPUs are slow, so this is generous | `900` |

## One-off overrides

To try a model once without editing the file (most specific wins):

```bash
docker compose exec toolbox python -m agent --model qwen3:4b      # command line
docker compose exec -e LLM_MODEL=qwen3:4b toolbox python -m agent # environment variable
```

`LLM_BACKEND`, `LLM_BASE_URL` and `LLM_CONTEXT_SIZE` work the same way. A different settings
file: `python -m agent --model-config my-model.yaml`.

## Using a hosted model (any OpenAI-compatible one)

A capable model on someone else's servers, no download, picked on the screen. It costs money
per use (you pay the provider) and the provider sees what the agent sees, so use it only on
your own apps.

**Pick a provider whose terms permit authorized security testing.** Claude's API connects fine
(the screen pre-fills its endpoint), but on 2026-12-12 it declined every breach task, even with
honest authorized-test framing, and the lab won't word prompts to get around that. So it is not
the brain for breach runs. The other ways to a capable brain are a rented cloud GPU running a
bigger open model, or fine-tuning a small local one (see the [roadmap](../brain/maps/roadmap.md)).

1. Start the whole sandbox (`docker compose up -d --build`), so the `model-gateway` service runs.
2. In the Character window (C), under **Add a hosted model**, type the model id (for Claude, e.g.
   `claude-sonnet-5-5`), the endpoint (for Claude: `https://api.anthropic.com/v1`) and your API
   key, then press **Save hosted model**. You can save it without a key and add the key later:
   it then shows **add your key** and runs with it wait.
3. Pick it in **Model** and start a run as usual.

It is saved in `hosted_models.json` in the repo folder, which git ignores, so the key is never
committed. Only the model gateway reads the key: the agent asks the gateway, and the gateway
passes the request on to the saved endpoint with your key. Claude works through Anthropic's
OpenAI-compatible endpoint, so no extra code is needed for it.

### A big local model on the host GPU (colibri)

To run a model too big for the `ollama` sandbox (e.g. a 35B MoE on an 8 GB GPU), serve it on the
**host** with [colibri](https://github.com/JustVugg/colibri) and point the gateway at it like any
hosted model. colibri uses Vulkan, so it works on AMD without ROCm. The gateway reaches a server on
the host at `host.docker.internal`, so save the hosted model with
`url: http://host.docker.internal:8000/v1` and any non-empty `key`. Two gotchas:

- Start colibri with `COLI_ALLOWED_HOSTS=host.docker.internal` (or `--allowed-host`), or it rejects
  the gateway's request with a 403 "Host header not allowed".
- The model name you save must match colibri's served id (`GET /v1/models`, e.g. `qwen3.6-colibri`).

The key still only crosses to `https` endpoints or to this machine (`localhost` / `host.docker.internal`).

## Using your own fine-tuned model

After training (M5), load the model into Ollama with a name (see
[`training/Modelfile.example`](../training/Modelfile.example)), then set `name:` in `model.yaml`
to that name. Score it with `eval/score.py` and keep it only if it beats the last one.
