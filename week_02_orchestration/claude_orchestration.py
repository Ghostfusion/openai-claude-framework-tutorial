"""Week 2 — Claude Agent SDK: custom tools, external MCP, and subagents.

Official references:
- https://code.claude.com/docs/en/agent-sdk/subagents
- https://code.claude.com/docs/en/agent-sdk/custom-tools
- https://code.claude.com/docs/en/agent-sdk/mcp
- https://code.claude.com/docs/en/tools-reference
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path
from typing import Any

from claude_agent_sdk import (
    AgentDefinition,
    ClaudeAgentOptions,
    create_sdk_mcp_server,
    tool,
)

from tutorial_kit import env, providers, ui
from tutorial_kit.claude_io import run_claude_query
from tutorial_kit.env import PROJECT_ROOT

WEEK_DIR = Path(__file__).resolve().parent
SAMPLE_APP_DIR = WEEK_DIR / "sample_app"
RUNBOOK_SERVER = PROJECT_ROOT / "tutorial_kit" / "mcp_runbooks.py"

LATENCY_TEXT = {
    "checkout": "checkout: p99 3.2s, pool waiting=41, error rate 4.1% (degraded)",
    "payments": "payments: p99 180ms, error rate 0.02% (healthy)",
    "search": "search: p99 240ms, error rate 0.05% (healthy)",
}

SYSTEM_PROMPT = (
    "You are the incident commander for a fictional Lumen operations team. "
    "You own the final response. For log-heavy analysis, delegate to the "
    "log_analyst subagent; for remediation checklists, use runbook_writer. "
    "You may call get_latency and the read-only runbooks MCP server. "
    "Stay read-only: do not modify files or run shell commands. "
    "Cite the file names you inspected and clearly separate evidence from hypotheses."
)


@tool(
    "get_latency",
    "Return a latency and saturation snapshot for a fictional Lumen service.",
    {"service": str},
)
async def get_latency(args: dict[str, Any]) -> dict[str, Any]:
    key = args["service"].strip().lower()
    text = LATENCY_TEXT.get(key, f"No latency snapshot for {key!r}.")
    return {"content": [{"type": "text", "text": text}]}


ops_server = create_sdk_mcp_server(
    name="ops",
    version="1.0.0",
    tools=[get_latency],
)


def build_options(*, model: str | None = None, cwd: Path | str = SAMPLE_APP_DIR) -> ClaudeAgentOptions:
    """Read-only multi-agent setup with programmatic subagents and two MCP servers."""
    return ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        setting_sources=[],
        cwd=str(cwd),
        model=model,
        env=providers.claude_env(),
        agents={
            "log_analyst": AgentDefinition(
                description=(
                    "Log analysis specialist. Use for reading log files, spotting error "
                    "patterns, and forming a root-cause hypothesis with cited lines."
                ),
                prompt=(
                    "You are a log analysis specialist. Read the relevant log files, "
                    "quote the strongest evidence lines with file names, and return one "
                    "concise root-cause hypothesis plus a confidence level. Do not edit files."
                ),
                tools=["Read", "Grep", "Glob"],
                model="inherit",
            ),
            "runbook_writer": AgentDefinition(
                description=(
                    "Remediation checklist writer. Use after a root cause is identified "
                    "to turn findings into a short ordered runbook."
                ),
                prompt=(
                    "You are a runbook writer. Given findings, produce 3-5 ordered "
                    "verification or remediation steps. Do not invent services or evidence."
                ),
                tools=["Read", "Glob"],
                model="inherit",
            ),
        },
        mcp_servers={
            "ops": ops_server,
            "runbooks": {
                "type": "stdio",
                "command": sys.executable,
                "args": [str(RUNBOOK_SERVER)],
            },
        },
        allowed_tools=[
            "Read",
            "Grep",
            "Glob",
            # Pre-approve the Agent tool so the main agent can invoke its defined subagents.
            "Agent",
            "mcp__ops__get_latency",
            "mcp__runbooks__lookup_runbook",
        ],
        # Hard availability limits: this week's agent is read-only.
        disallowed_tools=["Bash", "Write", "Edit", "NotebookEdit"],
        permission_mode="default",
        max_turns=12,
        max_budget_usd=0.75,
    )


def mcp_server_map(options: ClaudeAgentOptions) -> dict[str, Any]:
    if not isinstance(options.mcp_servers, dict):
        raise TypeError("This tutorial expects an inline mcp_servers mapping")
    return options.mcp_servers


async def offline_demo() -> None:
    ui.section("Claude Agent SDK — offline multi-agent + MCP configuration check")
    latency = await get_latency.handler({"service": "checkout"})
    ui.ok(f"in-process tool get_latency: {latency['content'][0]['text']}")

    options = build_options()
    assert isinstance(options.agents, dict)
    for name, definition in options.agents.items():
        ui.info(f"subagent {name!r}: tools={definition.tools} description={definition.description[:60]}...")
    servers = mcp_server_map(options)
    ui.info(f"MCP servers: {sorted(servers)}")
    ui.info(f"runbooks server config: type={servers['runbooks']['type']!r} command=python args={servers['runbooks']['args']}")
    ui.info(f"allowed_tools: {options.allowed_tools}")
    ui.info(f"disallowed_tools: {options.disallowed_tools}")
    ui.info(f"cwd: {options.cwd}")
    ui.info(f"max_turns: {options.max_turns}; max_budget_usd: {options.max_budget_usd}")
    ui.info("Programmatic AgentDefinition subagents are available through the Agent tool; they run in separate contexts.")
    ui.info("The main agent owns the final answer and delegates only bounded analysis/writing work.")


async def live_demo() -> None:
    env.require_anthropic_auth()
    options = build_options(model=providers.claude_live_model())
    ui.section("Claude Agent SDK — live incident commander with subagents + MCP")
    prompt = (
        "Investigate the checkout latency incident using service.log in the current "
        "directory. Delegate log analysis to log_analyst. Call get_latency for checkout "
        "and consult the runbooks MCP server for checkout. Then return a concise final "
        "summary: strongest evidence, likely root cause (hypothesis vs fact), and next "
        "verification step. Do not modify any files."
    )
    await run_claude_query(prompt, options)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="use the real Claude Agent SDK")
    args = parser.parse_args()
    asyncio.run(live_demo() if args.live else offline_demo())


if __name__ == "__main__":
    main()
