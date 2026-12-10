"""Command line entry point:  python -m agent --task "Test the Juice Shop login"

Run it inside the toolbox container (see docs/GETTING_STARTED.md), so the network sandbox applies.
"""

from __future__ import annotations

import argparse
import json
import sys

from .agent import Agent, juice_shop_solved, write_report
from . import referee
from .audit import AuditLog
from .llm import LLMClient
from .model_config import load as load_model_config
from .scope import Scope
from .tools import ToolRunner, load_loadout

DEFAULT_TASK = ("Assess every target in scope. Map each web app, look for the OWASP Top 10 "
                "(injection, broken access control, auth flaws, exposed data, misconfiguration), "
                "prove what you find and report it with a fix.")


def ask_operator(name: str, args: dict) -> bool:
    print(f"\n*** APPROVAL NEEDED: {name} {json.dumps(args)}")
    try:
        return input("Allow this action? [y/N] ").strip().lower() == "y"
    except EOFError:
        return False


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Run the AI security tester against in-scope targets.")
    p.add_argument("--scope", default="scope.yaml")
    p.add_argument("--task", default=DEFAULT_TASK)
    p.add_argument("--model-config", default=None, help="settings file that picks the model (default model.yaml)")
    p.add_argument("--model", default=None, help="one-off override of the model name, e.g. qwen3:4b")
    p.add_argument("--base-url", default=None, help="one-off override of the model server URL")
    p.add_argument("--backend", default=None, choices=("ollama", "openai"), help="one-off override of the server kind")
    p.add_argument("--loadout", default=None,
                   help="the agent's bag of tools for this job, e.g. loadouts/web-breach.yaml (default: every tool)")
    p.add_argument("--referee", default=None,
                   help="my app's win check, e.g. referees/myapp.yaml (default: the Juice Shop scoreboard)")
    p.add_argument("--auto-deny", action="store_true", help="deny every action that needs approval")
    p.add_argument("--auto-approve", action="store_true",
                   help="approve risky actions without asking (only in a throwaway lab)")
    a = p.parse_args(argv)

    scope = Scope.load(a.scope)
    audit = AuditLog()
    if a.auto_approve:
        approve = lambda n, x: True  # noqa: E731
    elif a.auto_deny:
        approve = lambda n, x: False  # noqa: E731
    else:
        approve = ask_operator
    runner = ToolRunner(scope, audit, approve=approve, tools=load_loadout(a.loadout) if a.loadout else None)
    model_cfg = load_model_config(a.model_config, name=a.model, base_url=a.base_url, backend=a.backend)

    print(f"Run {audit.run_id} | project {scope.project} | model {model_cfg.name} ({model_cfg.backend}, "
          f"context {model_cfg.context_size})")
    llm = LLMClient(model_cfg)
    if a.referee:  # my own app: secret markers the agent can only get by breaking in
        wins = referee.load(a.referee)
        kinds = {t.name: t.kind for t in runner.tools.values()}
        agent = Agent(scope, llm, runner, audit, nudges=3, proven=lambda: bool(referee.judge(wins, agent.messages, kinds)))
        summary = agent.run(a.task)
        proven = referee.judge(wins, agent.messages, kinds)
    else:  # Juice Shop: challenges newly solved on its own scoreboard
        before = juice_shop_solved(scope)
        agent = Agent(scope, llm, runner, audit, nudges=3,
                      proven=lambda: before is not None and bool((juice_shop_solved(scope) or before) - before))
        summary = agent.run(a.task)
        after = juice_shop_solved(scope)
        proven = sorted(after - before) if before is not None and after is not None else None
    audit.event("proof", scoreboard_readable=proven is not None, newly_solved=proven or [])
    report = write_report(scope, runner.findings, summary, "reports", audit.run_id, proven=proven)
    print(f"\nDone. {len(proven or [])} proven breaches, {len(runner.findings)} unverified findings. "
          f"Report: {report}\nAudit log: {audit.log_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
