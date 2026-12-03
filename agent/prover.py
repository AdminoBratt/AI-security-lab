"""The prover: runs the agent's proof scripts in their own container (see docker-compose.yml).

The toolbox drops each script into a shared queue folder; this loop runs it and writes the output
next to it. The prover container's only network holds just the scope proxy (agent/proof_proxy.py),
so the lock is the network itself, not checks inside Python that a script could undo.
Standard library only, so it runs from a single mounted file:

    python /opt/prover.py /workspace/proof-queue
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import time
from pathlib import Path

TIMEOUT = 60


def run_one(job: Path) -> None:
    running = job.with_suffix(".running")
    job.rename(running)
    try:
        with tempfile.TemporaryDirectory() as cwd:
            proc = subprocess.run([sys.executable, "-I", str(running)], capture_output=True, text=True,
                                  timeout=TIMEOUT, cwd=cwd)
        out = proc.stdout + (("\nSTDERR:\n" + proc.stderr) if proc.stderr.strip() else "")
        out = out.strip() or f"(no output, exit code {proc.returncode})"
    except subprocess.TimeoutExpired as exc:
        partial = exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        out = f"STOPPED: the script hit the {TIMEOUT}s limit. Output so far:\n{partial.strip() or '(none)'}"
    tmp = running.with_suffix(".part")
    tmp.write_text(out, encoding="utf-8")
    tmp.rename(running.with_suffix(".out"))  # rename = the toolbox never reads half an answer
    running.unlink()


def main(queue: str) -> None:
    q = Path(queue)
    while True:
        for job in sorted(q.glob("*.py")):
            run_one(job)
        time.sleep(0.2)


if __name__ == "__main__":
    main(sys.argv[1])
