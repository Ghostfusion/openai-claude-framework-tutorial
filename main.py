"""Course launcher: run any weekly tutorial lab from the project root.

Examples:
    uv run python main.py
    uv run python main.py --week 1 --offline
    uv run python main.py --week 2
    uv run python main.py --week 4 --quiz
"""

from __future__ import annotations

import argparse
import subprocess
import sys

WEEKS: dict[int, tuple[str, str, str]] = {
    1: (
        "week_01_foundations.lab",
        "Foundations",
        "Agents, loops, function tools, in-process MCP tools, structured output",
    ),
    2: (
        "week_02_orchestration.lab",
        "Tools, MCP & orchestration",
        "Handoffs, agents-as-tools, shared stdio MCP, Claude subagents",
    ),
    3: (
        "week_03_control_memory.lab",
        "Control, safety & memory",
        "Guardrails, approvals, permissions, hooks, sessions, cost",
    ),
    4: (
        "week_04_production_capstone.lab",
        "Production & capstone",
        "Observability, testing, incident-review capstone, decision guide",
    ),
}


def print_overview() -> None:
    print("OpenAI Agents SDK + Claude Agent SDK — 4-week interactive tutorial\n")
    for number, (_, title, description) in WEEKS.items():
        print(f"  Week {number}: {title} — {description}")
    print("\nRun a week's interactive menu:")
    for number in WEEKS:
        print(f"  uv run python main.py --week {number}")
    print("\nOr launch the browser UI:")
    print("  uv run python -m webui.app")
    print("\nOr run one mode directly:")
    print("  uv run python main.py --week 1 --offline")
    print("  uv run python main.py --week 1 --live")
    print("  uv run python main.py --week 1 --quiz")
    print("\nEach week also has its own folder with README.md, lab.py, examples, and tests.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run one of the four weekly tutorial labs.",
        epilog="Extra flags after --week N are passed to that week's lab (--offline, --live, --quiz).",
    )
    parser.add_argument("--week", "-w", type=int, choices=sorted(WEEKS), help="week number (1-4)")
    args, extra = parser.parse_known_args(argv)
    if args.week is None:
        print_overview()
        return 0

    module, title, _ = WEEKS[args.week]
    print(f"Launching Week {args.week}: {title} ...\n")
    command = [sys.executable, "-m", module, *extra]
    return subprocess.call(command)


if __name__ == "__main__":
    raise SystemExit(main())
