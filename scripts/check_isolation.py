"""Proves the sandbox works: the toolbox must reach the lab services and nothing else.

Run after `docker compose up -d`, from the repo folder, in any terminal (PowerShell too):

    python scripts/check_isolation.py

Practice targets (juice-shop, dvwa) are only checked if they are running, so this also
works for a sandbox started without targets: `docker compose up -d ollama toolbox`.
"""

from __future__ import annotations

import subprocess
import sys

PROBE = """
import urllib.request, sys
try:
    urllib.request.urlopen(sys.argv[1], timeout=8); sys.exit(0)
except Exception:
    sys.exit(1)
"""

INSIDE = {"ollama": "http://ollama:11434/", "juice-shop": "http://juice-shop:3000/", "dvwa": "http://dvwa/"}
OUTSIDE = ["http://example.com/", "http://1.1.1.1/", "https://github.com/"]


def running_services() -> set[str]:
    out = subprocess.run(["docker", "compose", "ps", "--services", "--status", "running"],
                         capture_output=True, text=True)
    return set(out.stdout.split()) if out.returncode == 0 else set()


def reachable(url: str) -> bool:
    r = subprocess.run(["docker", "compose", "exec", "-T", "toolbox", "python", "-c", PROBE, url],
                       capture_output=True, text=True)
    return r.returncode == 0


def main() -> int:
    up = running_services()
    if "toolbox" not in up:
        print("The toolbox isn't running. Start the sandbox first:  docker compose up -d ollama toolbox")
        return 1
    fail = False
    for service, url in INSIDE.items():
        if service not in up:
            print(f"SKIP    {url} ({service} is not started)")
        elif reachable(url):
            print(f"OK      {url} is reachable (expected)")
        else:
            print(f"PROBLEM {url} is NOT reachable")
            fail = True
    for url in OUTSIDE:
        if reachable(url):
            print(f"DANGER  {url} is reachable: the sandbox is leaking!")
            fail = True
        else:
            print(f"OK      {url} is blocked (expected)")
    print("Fix the problems above before running the agent." if fail else "Sandbox isolation looks correct.")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
