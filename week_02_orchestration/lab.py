"""Week 2 interactive lab: tools, MCP, handoffs, agents-as-tools, and Claude subagents."""

from __future__ import annotations

import argparse
import asyncio

from tutorial_kit import env, ui
from week_02_orchestration import claude_orchestration, openai_orchestration

QUIZ = [
    {
        "question": "When should an OpenAI Agents SDK workflow use a handoff instead of agent.as_tool()?",
        "options": {
            "A": "When the specialist should take ownership of the conversation and produce the next user-facing reply",
            "B": "When the manager must keep control of the final answer",
            "C": "Only when the specialist uses MCP",
        },
        "answer": "A",
        "explanation": "Handoffs transfer control; agents-as-tools keep the manager in charge and are bounded helper calls.",
    },
    {
        "question": "In the OpenAI Agents SDK, handoffs appear to the model as what?",
        "options": {
            "A": "A special system message that cannot be traced",
            "B": "Tools (for example transfer_to_network_specialist), so the model chooses when to delegate",
            "C": "Separate API endpoints outside the Runner",
        },
        "answer": "B",
        "explanation": "Handoffs are represented as tools, which is why the model can select them and traces can show them.",
    },
    {
        "question": "What gives Claude Agent SDK subagents context isolation?",
        "options": {
            "A": "They share the parent's full conversation and only hide tool outputs",
            "B": "Each subagent is a separate agent instance with its own context; only its final report returns to the parent",
            "C": "They run in a different Anthropic region",
        },
        "answer": "B",
        "explanation": "Intermediate tool calls stay inside the subagent, keeping the main context smaller.",
    },
    {
        "question": "Why register a Python function with @tool + create_sdk_mcp_server() in the Claude Agent SDK?",
        "options": {
            "A": "To run the function as an in-process MCP server without a separate process",
            "B": "To convert it into a Claude Code built-in tool",
            "C": "To make it run in the cloud",
        },
        "answer": "A",
        "explanation": "Custom tools are exposed through an in-process MCP server; allowed_tools pre-approves mcp__server__tool calls.",
    },
    {
        "question": "Which Claude option actually limits which tools exist for the agent (rather than pre-approving calls)?",
        "options": {
            "A": "allowed_tools",
            "B": "disallowed_tools and the tools list",
            "C": "max_turns",
        },
        "answer": "B",
        "explanation": "Current docs: allowed_tools pre-approves listed calls; other tools remain available and fall through to permission mode/canUseTool. To remove tools, use disallowed_tools or a tools list.",
    },
]


def compare() -> None:
    ui.section("Three ways to coordinate specialists")
    ui.info("OpenAI handoff: router transfers ownership; result.last_agent names the specialist that finished. Good for branching support/ops desks.")
    ui.info("OpenAI agent.as_tool: manager keeps ownership and calls specialists as bounded helpers. Good for synthesis-heavy workflows.")
    ui.info("Claude subagent (AgentDefinition): separate context, parallelizable, restricted tool set, returns final report to the parent via the Agent tool.")
    ui.info("Claude has no direct handoff primitive: the main agent stays the owner and delegates through subagents. Use programmatic AgentDefinition for SDK apps.")
    ui.info("MCP is the shared extension protocol: the same stdio runbook server is consumed by both SDKs.")


async def _offline_openai_handoff() -> None:
    await openai_orchestration.offline_handoff_demo()


async def _offline_openai_manager() -> None:
    await openai_orchestration.offline_manager_demo()


async def _offline_openai_mcp() -> None:
    await openai_orchestration.offline_mcp_demo()


async def _offline_claude() -> None:
    await claude_orchestration.offline_demo()


async def _live_openai_handoff() -> None:
    try:
        await openai_orchestration.live_handoff_demo()
    except env.MissingCredentialError as exc:
        ui.warn(str(exc))


async def _live_openai_mcp() -> None:
    try:
        await openai_orchestration.live_mcp_demo()
    except env.MissingCredentialError as exc:
        ui.warn(str(exc))


async def _live_claude() -> None:
    try:
        await claude_orchestration.live_demo()
    except env.MissingCredentialError as exc:
        ui.warn(str(exc))


def run_offline() -> int:
    async def _all() -> None:
        await openai_orchestration.offline_demo()
        await claude_orchestration.offline_demo()

    asyncio.run(_all())
    ui.section("Week 2 offline check complete")
    ui.ok("Handoffs, agents-as-tools, the shared MCP server, and Claude subagent config all worked offline.")
    return 0


def run_live() -> int:
    available = False
    if env.has_openai_auth():
        asyncio.run(_live_openai_handoff())
        asyncio.run(_live_openai_mcp())
        available = True
    else:
        ui.warn("OpenAI live demos skipped: set OPENAI_API_KEY.")
    if env.has_anthropic_auth():
        asyncio.run(_live_claude())
        available = True
    else:
        ui.warn("Claude live demo skipped: set ANTHROPIC_API_KEY (or a cloud-provider configuration).")
    return 0 if available else 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--offline", action="store_true")
    group.add_argument("--live", action="store_true")
    group.add_argument("--quiz", action="store_true")
    args = parser.parse_args(argv)
    if args.offline:
        return run_offline()
    if args.live:
        return run_live()
    if args.quiz:
        ui.run_quiz(QUIZ)
        return 0
    ui.interactive_menu(
        "Week 2 — Tools, MCP, and multi-agent orchestration",
        [
            ("Offline: OpenAI handoff (router -> specialist)", lambda: asyncio.run(_offline_openai_handoff())),
            ("Offline: OpenAI agents-as-tools (manager keeps reply)", lambda: asyncio.run(_offline_openai_manager())),
            ("Offline: shared stdio MCP runbook server", lambda: asyncio.run(_offline_openai_mcp())),
            ("Offline: Claude subagents + MCP configuration", lambda: asyncio.run(_offline_claude())),
            ("Live: OpenAI handoff (needs credentials)", lambda: asyncio.run(_live_openai_handoff())),
            ("Live: OpenAI MCP agent (needs credentials)", lambda: asyncio.run(_live_openai_mcp())),
            ("Live: Claude subagents + MCP (needs credentials)", lambda: asyncio.run(_live_claude())),
            ("Compare the orchestration styles", compare),
            ("Checkpoint quiz", lambda: ui.run_quiz(QUIZ)),
        ],
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
