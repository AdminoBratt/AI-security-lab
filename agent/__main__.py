"""Command line entry point:  python -m agent --task "Test the Juice Shop login"

Run it inside the toolbox container (see README), so the network sandbox applies.
"""

from __future__ import annotations

import argparse
import json
import sys

from .agent import Agent, write_report
from .audit import AuditLog
from .llm import LLMClient
from .scope import Scope
from .tools import ToolRunner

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
    p.add_argument("--model", default=None, help="model name on the server, e.g. qwen3:8b")
    p.add_argument("--base-url", default=None, help="OpenAI-compatible URL, default http://ollama:11434/v1")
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
    runner = ToolRunner(scope, audit, approve=approve)
    agent = Agent(scope, LLMClient(a.base_url, a.model), runner, audit)

    print(f"Run {audit.run_id} | project {scope.project} | model {agent.llm.model}")
    summary = agent.run(a.task)
    report = write_report(scope, runner.findings, summary, "reports", audit.run_id)
    print(f"\nDone. {len(runner.findings)} findings. Report: {report}\nAudit log: {audit.log_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
