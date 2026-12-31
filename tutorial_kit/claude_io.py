"""Shared display and execution helpers for live Claude Agent SDK demos."""

from __future__ import annotations

import json
from typing import Any

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ResultMessage,
    StreamEvent,
    SystemMessage,
    TextBlock,
    ThinkingBlock,
    ToolResultBlock,
    ToolUseBlock,
    UserMessage,
    query,
)

from . import ui


def _short(value: Any, limit: int = 240) -> str:
    text = value if isinstance(value, str) else json.dumps(value, default=str)
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 3] + "..."


def print_claude_message(message: Any, *, show_thinking: bool = False) -> None:
    """Print one SDK message in a compact, learner-friendly form."""
    if isinstance(message, SystemMessage):
        if message.subtype == "init":
            data = message.data or {}
            model = data.get("model", "unknown")
            tools = data.get("tools", [])
            print(f"[session init] model={model} tools={len(tools)} session_id={data.get('session_id', '?')}")
        elif message.subtype == "compact_boundary":
            print("[session] conversation compacted")
        return

    if isinstance(message, AssistantMessage):
        if message.error:
            print(f"[assistant error] {message.error}")
        for block in message.content:
            if isinstance(block, TextBlock):
                text = block.text.strip()
                if text:
                    print(f"Claude: {text}")
            elif isinstance(block, ToolUseBlock):
                print(f"[tool call] {block.name}({_short(block.input, 180)})")
            elif isinstance(block, ToolResultBlock):
                print(f"[tool result] error={block.is_error} {_short(block.content)}")
            elif isinstance(block, ThinkingBlock) and show_thinking:
                print(f"[thinking] {_short(block.thinking, 400)}")
        return

    if isinstance(message, UserMessage):
        # Tool results arrive as UserMessage; user prompts are echoed only when not a list.
        if isinstance(message.content, list):
            for block in message.content:
                if isinstance(block, ToolResultBlock):
                    print(f"[tool result] error={block.is_error} {_short(block.content)}")
        return

    if isinstance(message, StreamEvent):
        # Partial streaming events are opt-in via include_partial_messages=True.
        event = message.event or {}
        if event.get("type") == "content_block_delta":
            delta = event.get("delta") or {}
            if delta.get("type") == "text_delta":
                print(delta.get("text", ""), end="", flush=True)
        return

    if isinstance(message, ResultMessage):
        print(
            f"[result] subtype={message.subtype} is_error={message.is_error} "
            f"turns={message.num_turns} cost_usd={message.total_cost_usd} "
            f"session_id={message.session_id}"
        )
        if message.subtype != "success" or message.is_error:
            if message.result:
                print(f"[result error] {_short(message.result, 500)}")
            if message.errors:
                print(f"[errors] {_short(message.errors, 500)}")
        elif message.structured_output is not None:
            print("[structured_output]")
            print(json.dumps(message.structured_output, indent=2, default=str))
        elif message.result:
            # Avoid duplicating long assistant text that already streamed.
            pass


async def run_claude_query(
    prompt: str,
    options: ClaudeAgentOptions,
    *,
    show_thinking: bool = False,
) -> ResultMessage | None:
    """Run one live ``query()`` call, print messages, and return its last ResultMessage."""
    final: ResultMessage | None = None
    try:
        async for message in query(prompt=prompt, options=options):
            print_claude_message(message, show_thinking=show_thinking)
            if isinstance(message, ResultMessage):
                final = message
    except Exception as exc:  # friendly failure inside an interactive tutorial
        ui.warn(f"Claude Agent SDK call failed: {type(exc).__name__}: {exc}")
        ui.info(
            "Check credentials, network access, and that the bundled Claude Code CLI can run. "
            "Offline labs remain available without a key."
        )
    return final
