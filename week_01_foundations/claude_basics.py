"""Week 1 — Claude Agent SDK: query(), message stream, in-process MCP tool, structured output.

Official references:
- https://code.claude.com/docs/en/agent-sdk/quickstart
- https://code.claude.com/docs/en/agent-sdk/agent-loop
- https://code.claude.com/docs/en/agent-sdk/custom-tools
- https://code.claude.com/docs/en/agent-sdk/structured-outputs
- https://code.claude.com/docs/en/agent-sdk/python
"""

from __future__ import annotations

import argparse
import asyncio
import importlib.metadata
import json
import subprocess
from pathlib import Path
from typing import Any, Literal

import claude_agent_sdk
from claude_agent_sdk import (
    ClaudeAgentOptions,
    ResultMessage,
    create_sdk_mcp_server,
    tool,
)
from pydantic import BaseModel

from tutorial_kit import env, providers, ui
from tutorial_kit.claude_io import run_claude_query
from week_01_foundations.service_data import lookup_owner, lookup_status

SYSTEM_PROMPT = (
    "You are Lumen's operations assistant. Answer questions about the fictional "
    "checkout, payments, and search services. Always use the ops MCP tools for "
    "owners and status instead of guessing. Keep answers short and concrete."
)


@tool(
    "lookup_service_owner",
    "Return the on-call owner for a fictional Lumen service.",
    {"service": str},
)
async def lookup_service_owner(args: dict[str, Any]) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": lookup_owner(args["service"])}]}


@tool(
    "get_service_status",
    "Return the current status of a fictional Lumen service.",
    {"service": str},
)
async def get_service_status(args: dict[str, Any]) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": lookup_status(args["service"])}]}


# In-process MCP server: no subprocess, no network transport; the functions run in this process.
ops_server = create_sdk_mcp_server(
    name="ops",
    version="1.0.0",
    tools=[lookup_service_owner, get_service_status],
)


class IncidentSummary(BaseModel):
    """Typed summary returned in ResultMessage.structured_output."""

    service: str
    severity: Literal["low", "medium", "high"]
    owner: str
    next_action: str


def mcp_server_map(options: ClaudeAgentOptions) -> dict[str, Any]:
    """Return the configured MCP server map, or raise if a config path was supplied."""
    if not isinstance(options.mcp_servers, dict):
        raise TypeError("This tutorial expects an inline mcp_servers mapping")
    return options.mcp_servers


def output_schema(options: ClaudeAgentOptions) -> dict[str, Any]:
    """Return the configured output JSON Schema, or raise if structured output is off."""
    if not isinstance(options.output_format, dict) or not isinstance(options.output_format.get("schema"), dict):
        raise TypeError("This tutorial expects an output_format JSON Schema")
    return options.output_format["schema"]


def build_options(*, model: str | None = None, with_output_schema: bool = True) -> ClaudeAgentOptions:
    """Build an isolated SDK session: no user/project settings, no filesystem tools by default."""
    kwargs: dict[str, Any] = {
        "system_prompt": SYSTEM_PROMPT,
        "mcp_servers": {"ops": ops_server},
        # MCP tools require explicit permission; allowed_tools pre-approves these two calls.
        "allowed_tools": [
            "mcp__ops__lookup_service_owner",
            "mcp__ops__get_service_status",
        ],
        # Empty list: do not load user, project, or local settings/CLAUDE.md/hooks.
        "setting_sources": [],
        "permission_mode": "default",
        "max_turns": 6,
        "model": model,
        "env": providers.claude_env(),
    }
    if with_output_schema:
        kwargs["output_format"] = {
            "type": "json_schema",
            "schema": IncidentSummary.model_json_schema(),
        }
    return ClaudeAgentOptions(**kwargs)


def bundled_cli_version() -> str:
    """Ask the bundled Claude Code binary for its version without making an API call."""
    bundled = Path(claude_agent_sdk.__file__).resolve().parent / "_bundled"
    candidates = [bundled / "claude.exe", bundled / "claude"]
    exe = next((path for path in candidates if path.exists()), None)
    if exe is None:
        return "not bundled (install Claude Code on PATH)"
    try:
        completed = subprocess.run(
            [str(exe), "--version"],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return f"unavailable ({type(exc).__name__})"
    return (completed.stdout or completed.stderr).strip() or "unknown"


async def offline_demo() -> None:
    """Verify the in-process tool, schema, and options without an Anthropic API call."""
    ui.section("Claude Agent SDK — offline checks (no API key)")
    ui.info(f"claude-agent-sdk package: {importlib.metadata.version('claude-agent-sdk')}")
    ui.info(f"bundled Claude Code CLI: {bundled_cli_version()}")

    # The @tool wrapper is a plain Python object; its handler can be called directly in tests.
    owner_reply = await lookup_service_owner.handler({"service": "checkout"})
    ui.ok(f"in-process tool reply: {owner_reply['content'][0]['text']}")
    status_reply = await get_service_status.handler({"service": "checkout"})
    ui.ok(f"in-process tool reply: {status_reply['content'][0]['text']}")

    options = build_options()
    servers = mcp_server_map(options)
    ui.info(f"mcp_servers: {list(servers)} (ops server type: {servers['ops']['type']!r})")
    ui.info(f"allowed_tools: {options.allowed_tools}")
    ui.info(f"setting_sources: {options.setting_sources} (isolated from local Claude Code settings)")
    ui.info(f"permission_mode: {options.permission_mode!r}; max_turns: {options.max_turns}")
    schema = output_schema(options)
    ui.info(f"structured output schema fields: {sorted(schema['properties'])}")
    ui.info(
        "The live loop yields SystemMessage(init), AssistantMessage blocks, "
        "UserMessage tool results, and a final ResultMessage."
    )
    ui.info(
        "Run with --live (or use the menu) to let Claude call the tools and populate "
        "ResultMessage.structured_output."
    )


async def live_demo() -> None:
    """Run one real Claude Agent SDK query; requires Anthropic credentials."""
    env.require_anthropic_auth()
    options = build_options(model=providers.claude_live_model(), with_output_schema=True)
    ui.section("Claude Agent SDK — live query() with in-process MCP tools")
    prompt = (
        "Use the ops tools to look up the owner and current status of the checkout "
        "service, then return an IncidentSummary for incident INC-42: checkout p99 "
        "latency is 3.2s and the error rate is 4.1%. Choose a severity and one next action."
    )
    final = await run_claude_query(prompt, options)
    if isinstance(final, ResultMessage):
        if final.structured_output is not None:
            try:
                typed = IncidentSummary.model_validate(final.structured_output)
                ui.ok(f"validated structured_output: {typed.model_dump()}")
            except Exception as exc:
                ui.warn(f"structured_output did not validate: {type(exc).__name__}: {exc}")
                ui.info(f"raw structured_output: {json.dumps(final.structured_output, default=str)}")
        else:
            ui.warn("No structured_output in the ResultMessage; inspect the printed result above.")
        if final.total_cost_usd is not None:
            ui.info(f"estimated total_cost_usd={final.total_cost_usd:.4f} (client-side estimate)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="use the real Claude Agent SDK")
    args = parser.parse_args()
    asyncio.run(live_demo() if args.live else offline_demo())


if __name__ == "__main__":
    main()
