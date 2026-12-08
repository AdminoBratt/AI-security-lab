"""Bridge between the screen (ui/) and the agent. Run it inside the toolbox, next to the agent:

    docker compose exec toolbox python -m agent.ui_bridge

It opens no network port. The screen and the bridge talk through small files in runs/ui/ (the
repo folder is shared with the container), so the sandbox stays sealed. All the screen can do is
start an ordinary `python -m agent` run with the tools it picked, answer the run's approval
questions, stop it, and put one of my own running projects in scope through scripts/add_target.py
(only after I typed "I own this"; the script's own checks, such as no public IPs, still apply). The scope guard inside the agent checks every action, as always.

Files in runs/ui/: status.json (written here), start.json, answer.json and stop (written by the screen).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

import requests
import yaml

from . import referee
from .model_config import load as load_model_config
from .model_gateway import PORT, hosted
from .scope import Scope
from .tools import TOOLS, forged_tool

BOX = Path("runs/ui")
KNOWN_TOOLS = {t.name for t in TOOLS}  # MCP tools stay command-line only: each needs its own server


_saving = threading.Lock()  # the run's watcher thread saves too; two writers on one status.tmp would collide


def save(status: dict) -> None:
    with _saving:
        tmp = BOX / "status.tmp"
        tmp.write_text(json.dumps(status), encoding="utf-8")
        tmp.replace(BOX / "status.json")  # atomic, so the screen never reads half a file


def take(name: str) -> dict | None:
    """Read and remove one message from the screen, or None if there is none."""
    path = BOX / name
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    path.unlink(missing_ok=True)
    try:
        return json.loads(text or "{}")
    except json.JSONDecodeError:
        return {}


def installed_models(cfg) -> list[dict]:
    """The models the model server actually has, with their size in GB where it says. [] if it can't be reached."""
    try:
        if cfg.backend == "ollama":
            tags = requests.get(f"{cfg.base_url}/api/tags", timeout=5).json()["models"]
            return [{"name": m["name"], "gb": round(m.get("size", 0) / 1e9, 1) or None} for m in tags]
        return [{"name": m["id"], "gb": None} for m in requests.get(f"{cfg.base_url}/v1/models", timeout=5).json()["data"]]
    except (requests.RequestException, ValueError, KeyError, TypeError):
        return []


def lab_info() -> dict:
    scope = Scope.load("scope.yaml")
    targets = [f"{t.host or t.cidr}:{','.join(map(str, t.ports))}" if t.ports else str(t.host or t.cidr)
               for t in scope.targets]
    cfg = load_model_config()
    return {"model": cfg.name, "models": installed_models(cfg), "scope": {
        "targets": targets, "code": [str(p) for p in scope.code_paths],
        "tests": sorted(scope.allowed_tests), "ask": sorted(scope.needs_approval)}}


def agent_cmd(req: dict) -> list[str]:
    """The command for one run. Only known built-in or forged tool names get through; the task is one argv item."""
    tools = [t for t in req.get("tools") or [] if t in KNOWN_TOOLS or forged_tool(str(t))]
    if not tools:
        raise ValueError("no known tools equipped")
    loadout = BOX / "loadout.yaml"
    loadout.write_text(yaml.safe_dump({"tools": tools}), encoding="utf-8")
    cmd = [sys.executable, "-m", "agent", "--loadout", str(loadout)]
    model = str(req.get("model") or "")
    if re.fullmatch(r"\w[\w.:/-]{0,79}", model):  # a model name, never a flag
        cmd += ["--model", model]
        if model in hosted():  # a hosted model is reached through the gateway, which holds its key
            if not str(hosted()[model].get("key") or "").strip():
                raise ValueError(f"No API key saved for {model}. Add your key in the Character window.")
            cmd += ["--backend", "openai", "--base-url", f"http://model-gateway:{PORT}"]
    if req.get("referee"):  # my own app's win check from the Socket; referee.load rejects a bad marker
        path = BOX / "referee.yaml"
        path.write_text(yaml.safe_dump({"wins": req["referee"]}), encoding="utf-8")
        referee.load(path)
        cmd += ["--referee", str(path)]
    task = str(req.get("task") or "")[:2000]
    return cmd + ["--task", task] if task else cmd


def run(cmd: list[str], status: dict) -> None:
    """Run the agent, turning its approval questions into status updates and the screen's answers
    into y/n on its input. A stop message kills it (the kill switch)."""
    status.update(state="running", run_id=None, ask=None, error=None)
    save(status)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, bufsize=1)
    stopped = threading.Event()

    def watch() -> None:  # the kill switch and the heartbeat, while the run's output is being read
        while proc.poll() is None:
            if take("stop") is not None:
                stopped.set()
                proc.kill()
            status["alive"] = time.time()
            save(status)
            time.sleep(0.5)

    threading.Thread(target=watch, daemon=True).start()
    assert proc.stdout and proc.stdin
    for line in proc.stdout:
        print(line, end="")
        if line.startswith("Run ") and status["run_id"] is None:
            status["run_id"] = line.split()[1]
        if line.startswith("*** APPROVAL NEEDED:"):
            status.update(state="asking", ask=line.split(":", 1)[1].strip())
            save(status)
            answer = None
            while answer is None and proc.poll() is None:
                answer = take("answer.json")
                time.sleep(0.3)
            if answer is not None:
                proc.stdin.write("y\n" if answer.get("allow") is True else "n\n")
                proc.stdin.flush()
            status.update(state="running", ask=None)
            save(status)
    code = proc.wait()
    status.update(state="stopped" if stopped.is_set() else "done" if code == 0 else "error", ask=None)
    save(status)


def add_scope(req: dict, status: dict) -> None:
    """Put a project I own in scope, the same way the command line does. Its answer goes on the status."""
    url = str(req.get("url") or "")
    if str(req.get("own") or "").strip().lower() != "i own this" or not re.fullmatch(r"https?://[\w.:\[\]-]+/?", url):
        status["scope_note"] = "Not added: type \"I own this\" and give a host:port."
        return
    done = subprocess.run([sys.executable, "scripts/add_target.py", str(req.get("name") or ""), "--url", url, "--i-own-this"],
                          capture_output=True, text=True, timeout=60)
    status["scope_note"] = f"Added {url} to scope." if done.returncode == 0 else f"Not added: {(done.stderr or done.stdout).strip()[-300:]}"
    status.update(lab_info())  # the screen sees the new fence at once


def main() -> int:
    BOX.mkdir(parents=True, exist_ok=True)
    for stale in ("start.json", "answer.json", "stop", "scope.json"):
        (BOX / stale).unlink(missing_ok=True)
    status = {"state": "idle", **lab_info()}
    print("Bridge ready. Start the screen with `npm run dev` in ui/ on the host. Ctrl+C stops the bridge.")
    while True:
        status["alive"] = time.time()
        save(status)
        req = take("start.json")
        if req is not None:
            try:
                run(agent_cmd(req), status)
            except ValueError as exc:
                status.update(state="error", error=str(exc))
        req = take("scope.json")
        if req is not None and status["state"] not in ("running", "asking"):
            add_scope(req, status)
        time.sleep(1)


if __name__ == "__main__":
    sys.exit(main())
