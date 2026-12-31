"""Week 1 interactive lab: foundations for both agent SDKs.

Examples:
    uv run python -m week_01_foundations.lab --offline
    uv run python -m week_01_foundations.lab --live
    uv run python -m week_01_foundations.lab --quiz
    uv run python -m week_01_foundations.lab
"""

from __future__ import annotations

import argparse
import asyncio

from tutorial_kit import env, ui
from week_01_foundations import claude_basics, openai_basics

QUIZ = [
    {
        "question": "Which object owns the orchestration loop in the OpenAI Agents SDK?",
        "options": {
            "A": "The Agent, because it is an LLM with instructions",
            "B": "The Runner, which calls the model, runs tools, follows handoffs, and returns a result",
            "C": "A separate OpenAI-hosted process, one per conversation",
        },
        "answer": "B",
        "explanation": "Agent is configuration; Runner.run / run_sync / run_streamed drives the loop.",
    },
    {
        "question": "In the Claude Agent SDK, what does query() actually do under the hood?",
        "options": {
            "A": "Calls the Anthropic Messages API directly in-process and asks you to implement tool dispatch",
            "B": "Spawns the bundled Claude Code CLI process and communicates with it over stdio",
            "C": "Starts a remote Anthropic-hosted agent container",
        },
        "answer": "B",
        "explanation": "The SDK embeds Claude Code's agent loop via a bundled CLI subprocess; tools run on that side.",
    },
    {
        "question": "How do you expose a Python function as a custom tool in the Claude Agent SDK?",
        "options": {
            "A": "Decorate it with @function_tool and pass it in Agent(tools=[...])",
            "B": "Decorate it with @tool, wrap it with create_sdk_mcp_server(), and pass the server via mcp_servers",
            "C": "Write a requirements.txt entry; the SDK discovers functions automatically",
        },
        "answer": "B",
        "explanation": "Custom tools are in-process MCP servers. allowed_tools should include mcp__<server>__<tool> to pre-approve them.",
    },
    {
        "question": "What does ClaudeAgentOptions(setting_sources=[]) do?",
        "options": {
            "A": "Disables all tools",
            "B": "Skips loading user, project, and local settings, CLAUDE.md, and filesystem skills/hooks",
            "C": "Forces the agent to run without an API key",
        },
        "answer": "B",
        "explanation": "It gives an isolated session. Some host-level inputs still load; see the Claude docs on settingSources.",
    },
    {
        "question": "Which statement about structured output is correct?",
        "options": {
            "A": "OpenAI uses output_type on Agent; Claude uses output_format and reads ResultMessage.structured_output",
            "B": "Both SDKs require you to parse free-form JSON with regex",
            "C": "Claude returns structured data in AssistantMessage.text",
        },
        "answer": "A",
        "explanation": "OpenAI validates output_type (e.g., Pydantic); Claude validates against the JSON Schema in output_format.",
    },
]


def compare() -> None:
    ui.section("How the two SDKs differ at the loop level")
    ui.info("OpenAI Agents SDK: your Python process runs the loop. Runner calls the model, executes local tools, and follows handoffs.")
    ui.info("Claude Agent SDK: the SDK spawns the Claude Code CLI. The CLI runs the loop and built-in tools; your code streams messages and controls permissions/hooks.")
    ui.info("OpenAI stream surface: Runner.run returns final_output; run_streamed yields stream events and final_output after completion.")
    ui.info("Claude message surface: SystemMessage(init) -> AssistantMessage(s) -> UserMessage(tool results) -> ... -> ResultMessage.")
    ui.info("Shared concept: both separate model reasoning from application-owned tools, and both support MCP and structured output.")


async def _run_openai_offline() -> None:
    await openai_basics.offline_demo()


async def _run_claude_offline() -> None:
    await claude_basics.offline_demo()


async def _run_openai_live() -> None:
    await openai_basics.live_demo()


async def _run_claude_live() -> None:
    await claude_basics.live_demo()


def run_offline() -> int:
    asyncio.run(openai_basics.offline_demo())
    asyncio.run(claude_basics.offline_demo())
    ui.section("Week 1 offline check complete")
    ui.ok("Both SDK integrations are installed and their offline paths ran.")
    return 0


def run_live() -> int:
    ok_openai = asyncio.run(_maybe_openai_live()) if env.has_openai_auth() else False
    if not env.has_openai_auth():
        ui.warn("OpenAI live demo skipped: OPENAI_API_KEY (or OPENAI_BASE_URL) is not set.")
    ok_claude = asyncio.run(_maybe_claude_live()) if env.has_anthropic_auth() else False
    if not env.has_anthropic_auth():
        ui.warn("Claude live demo skipped: no Anthropic credentials found.")
    return 0 if (ok_openai or ok_claude) else 2


async def _maybe_openai_live() -> bool:
    try:
        await openai_basics.live_demo()
        return True
    except env.MissingCredentialError as exc:
        ui.warn(str(exc))
        return False


async def _maybe_claude_live() -> bool:
    try:
        await claude_basics.live_demo()
        return True
    except env.MissingCredentialError as exc:
        ui.warn(str(exc))
        return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--offline", action="store_true", help="run both offline demos and exit")
    group.add_argument("--live", action="store_true", help="run both live demos and exit")
    group.add_argument("--quiz", action="store_true", help="run the checkpoint quiz and exit")
    args = parser.parse_args(argv)

    if args.offline:
        return run_offline()
    if args.live:
        return run_live()
    if args.quiz:
        ui.run_quiz(QUIZ)
        return 0

    ui.interactive_menu(
        "Week 1 — Foundations: agents, loops, tools, structured outputs",
        [
            ("Offline: OpenAI scripted tool loop + typed output", lambda: asyncio.run(_run_openai_offline())),
            ("Offline: Claude SDK setup + in-process MCP tool", lambda: asyncio.run(_run_claude_offline())),
            ("Live: OpenAI first agent (needs credentials)", lambda: asyncio.run(_run_openai_live())),
            ("Live: Claude first agent (needs credentials)", lambda: asyncio.run(_run_claude_live())),
            ("Compare the two loops and message streams", compare),
            ("Checkpoint quiz", lambda: ui.run_quiz(QUIZ)),
        ],
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
