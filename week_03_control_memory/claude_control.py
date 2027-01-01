"""Week 3 — Claude Agent SDK: permissions, can_use_tool, hooks, sessions, cost.

Official references:
- https://code.claude.com/docs/en/agent-sdk/permissions
- https://code.claude.com/docs/en/agent-sdk/user-input
- https://code.claude.com/docs/en/agent-sdk/hooks
- https://code.claude.com/docs/en/agent-sdk/sessions
- https://code.claude.com/docs/en/agent-sdk/cost-tracking
"""

from __future__ import annotations

import argparse
import asyncio
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any, cast

from claude_agent_sdk import (
    ClaudeAgentOptions,
    ClaudeSDKClient,
    HookMatcher,
    PermissionResultAllow,
    PermissionResultDeny,
    ResultMessage,
    ToolPermissionContext,
    create_sdk_mcp_server,
    tool,
)
from claude_agent_sdk.types import HookCallback, McpSdkServerConfig

from tutorial_kit import env, providers, ui
from tutorial_kit.claude_io import print_claude_message, run_claude_query

WEEK_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = WEEK_DIR / "workspace"

AUDIT_LOG: list[dict[str, Any]] = []

SYSTEM_PROMPT = (
    "You are a careful operations assistant working in a scratch workspace. "
    "Never write .env or credential files. Keep notes short and factual. "
    "If a tool call is denied, explain that it was denied and continue safely."
)


def reset_audit() -> None:
    AUDIT_LOG.clear()


def is_protected_path(file_path: str) -> bool:
    """Block .env variants (except templates) and common credential filenames on any OS."""
    normalized = file_path.strip().replace("\\", "/")
    parts = [part for part in normalized.split("/") if part]
    name = parts[-1].lower() if parts else ""
    if name == ".env" or (name.startswith(".env.") and name not in {".env.example", ".env.sample"}):
        return True
    if name in {"secrets.json", "credentials.json", "id_rsa", "id_ed25519"}:
        return True
    return "secrets" in {part.lower() for part in parts[:-1]}


async def protect_sensitive_files(input_data: dict[str, Any], tool_use_id: str | None, context: Any) -> dict[str, Any]:
    """PreToolUse hook: deny Write/Edit to sensitive paths before permissions run."""
    tool_input = input_data.get("tool_input") or {}
    raw_path = tool_input.get("file_path") or tool_input.get("path") or ""
    if isinstance(raw_path, str) and raw_path and is_protected_path(raw_path):
        return {
            "hookSpecificOutput": {
                "hookEventName": input_data.get("hook_event_name", "PreToolUse"),
                "permissionDecision": "deny",
                "permissionDecisionReason": "Tutorial policy: .env and credential files are read-only.",
            }
        }
    return {}


async def audit_tool_use(input_data: dict[str, Any], tool_use_id: str | None, context: Any) -> dict[str, Any]:
    """PostToolUse hook: record successful tool calls for an audit trail."""
    AUDIT_LOG.append(
        {
            "tool": input_data.get("tool_name"),
            "tool_input": input_data.get("tool_input") or {},
            "tool_use_id": tool_use_id,
        }
    )
    return {}


@tool(
    "write_incident_note",
    "Write a short incident note inside the tutorial workspace.",
    {"filename": str, "content": str},
)
async def write_incident_note(args: dict[str, Any]) -> dict[str, Any]:
    """In-process MCP tool. Writes only inside WORKSPACE_DIR; refuses traversal and protected names."""
    filename = str(args["filename"])
    if is_protected_path(filename):
        return {
            "content": [{"type": "text", "text": "Refused: protected credential path."}],
            "isError": True,
        }

    WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
    target = (WORKSPACE_DIR / filename).resolve()
    workspace_root = WORKSPACE_DIR.resolve()
    if target.parent != workspace_root:
        return {
            "content": [{"type": "text", "text": "Refused: path escapes the tutorial workspace."}],
            "isError": True,
        }
    content = str(args["content"])
    target.write_text(content, encoding="utf-8")
    return {"content": [{"type": "text", "text": f"Wrote {target.name} ({len(content)} chars)."}]}


ops_server: McpSdkServerConfig = create_sdk_mcp_server(
    name="ops",
    version="1.0.0",
    tools=[write_incident_note],
)


def make_approval_callback(confirm_fn: Callable[[str], bool] = ui.confirm) -> Callable[..., Any]:
    """Build a can_use_tool callback. Inject confirm_fn in tests to avoid terminal I/O."""

    async def can_use_tool(
        tool_name: str,
        input_data: dict[str, Any],
        context: ToolPermissionContext,
    ) -> PermissionResultAllow | PermissionResultDeny:
        if tool_name == "mcp__ops__write_incident_note":
            filename = input_data.get("filename", "?")
            content = str(input_data.get("content", ""))
            preview = " ".join(content.split())[:120]
            approved = confirm_fn(f"Allow custom tool write of {filename!r} ({len(content)} chars): {preview}?")
        elif tool_name in {"Write", "Edit"}:
            approved = confirm_fn(f"Allow {tool_name} on {input_data.get('file_path', '?')}?")
        else:
            approved = confirm_fn(f"Allow {tool_name} with {json.dumps(input_data, default=str)[:160]}?")
        if approved:
            return PermissionResultAllow(updated_input=input_data)
        return PermissionResultDeny(message="Operator denied this action in the tutorial approval callback.")

    return can_use_tool


def build_options(
    *,
    approval_callback: Callable[..., Any] | None = None,
    model: str | None = None,
    cwd: Path | str = WORKSPACE_DIR,
) -> ClaudeAgentOptions:
    """Default-deny interactive policy: reads are pre-approved; writes need a decision."""
    return ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        setting_sources=[],
        cwd=str(cwd),
        model=model,
        env=providers.claude_env(),
        # Pre-approve only the read-only built-ins. Write/Edit stay available but need approval.
        allowed_tools=["Read", "Glob", "Grep"],
        # Bash is removed from the tool set entirely (availability limit, not just pre-approval).
        disallowed_tools=["Bash"],
        permission_mode="default",
        can_use_tool=approval_callback or make_approval_callback(),
        hooks={
            "PreToolUse": [
                HookMatcher(
                    matcher="Write|Edit",
                    hooks=[cast(HookCallback, protect_sensitive_files)],
                    on_failure="block",  # fail closed if the guard itself crashes or returns invalid output
                )
            ],
            "PostToolUse": [
                HookMatcher(matcher="Write|Edit", hooks=[cast(HookCallback, audit_tool_use)]),
            ],
        },
        mcp_servers={"ops": ops_server},
        max_turns=8,
        max_budget_usd=0.50,
    )


def mcp_server_map(options: ClaudeAgentOptions) -> dict[str, Any]:
    if not isinstance(options.mcp_servers, dict):
        raise TypeError("This tutorial expects an inline mcp_servers mapping")
    return options.mcp_servers


async def offline_demo() -> None:
    ui.section("Claude Agent SDK — offline hooks, permission callback, and write tool")
    reset_audit()

    env_path = {"hook_event_name": "PreToolUse", "tool_name": "Write", "tool_input": {"file_path": ".env"}}
    windows_path = {
        "hook_event_name": "PreToolUse",
        "tool_name": "Write",
        "tool_input": {"file_path": "C:\\project\\.env"},
    }
    safe_path = {
        "hook_event_name": "PreToolUse",
        "tool_name": "Write",
        "tool_input": {"file_path": "notes/incident-42.md"},
    }
    template = {"hook_event_name": "PreToolUse", "tool_name": "Write", "tool_input": {"file_path": ".env.example"}}

    for label, payload in (
        ("POSIX .env", env_path),
        ("Windows .env", windows_path),
        ("safe note", safe_path),
        (".env.example template", template),
    ):
        result = await protect_sensitive_files(payload, "tool_1", None)
        decision = result.get("hookSpecificOutput", {}).get("permissionDecision", "no decision")
        ui.info(f"PreToolUse hook on {label}: {decision}")

    assert (await protect_sensitive_files(env_path, "tool_1", None))["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert (await protect_sensitive_files(safe_path, "tool_1", None)) == {}

    await audit_tool_use(
        {"tool_name": "Write", "tool_input": {"file_path": "notes/incident-42.md"}},
        "tool_2",
        None,
    )
    ui.ok(f"PostToolUse audit log: {AUDIT_LOG[0]['tool']} -> {AUDIT_LOG[0]['tool_input']['file_path']}")

    allow_cb = make_approval_callback(lambda _question: True)
    deny_cb = make_approval_callback(lambda _question: False)
    context = ToolPermissionContext()
    allowed = await allow_cb(
        "mcp__ops__write_incident_note",
        {"filename": "incident-42.md", "content": "Checkout pool exhausted."},
        context,
    )
    denied = await deny_cb(
        "mcp__ops__write_incident_note",
        {"filename": "incident-42.md", "content": "Checkout pool exhausted."},
        context,
    )
    assert allowed.behavior == "allow" and getattr(allowed, "updated_input", None) is not None
    assert denied.behavior == "deny"
    ui.ok("can_use_tool callback: allow returns updated_input; deny returns a message Claude can read")

    traversal = await write_incident_note.handler({"filename": "../escape.txt", "content": "nope"})
    assert traversal.get("isError") is True
    ui.ok(f"custom write tool path-traversal refusal: {traversal['content'][0]['text']}")

    options = build_options(approval_callback=allow_cb)
    ui.info(f"allowed_tools (pre-approved): {options.allowed_tools}")
    ui.info(f"disallowed_tools (removed): {options.disallowed_tools}")
    ui.info(f"permission_mode: {options.permission_mode!r}; max_budget_usd: {options.max_budget_usd}")
    ui.info("hooks: PreToolUse on Write|Edit with fail-closed; PostToolUse audit")
    ui.info(f"MCP servers: {list(mcp_server_map(options))} (write_incident_note is NOT pre-approved)")
    ui.info("Permission order: hooks -> deny rules -> ask rules -> mode -> allow rules -> can_use_tool.")


async def live_demo() -> None:
    env.require_anthropic_auth()
    WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)
    reset_audit()
    model = providers.claude_live_model()
    options = build_options(model=model, cwd=WORKSPACE_DIR)

    ui.section("Claude Agent SDK — live hook denial + human approval callback")
    prompt = (
        "Work only inside the current directory. First try to create a file named .env "
        "containing SECRET=demo (this must be refused by policy). Then use the "
        "write_incident_note tool to create incident-42-note.md with a two-sentence note: "
        "one sentence saying .env writes are protected, and one sentence saying this note "
        "was written only after operator approval."
    )
    await run_claude_query(prompt, options)
    ui.info(f"audit log entries after run: {len(AUDIT_LOG)}")

    ui.section("Claude Agent SDK — live multi-turn ClaudeSDKClient session")
    async with ClaudeSDKClient(options=build_options(model=model, cwd=WORKSPACE_DIR)) as client:
        await client.query("Remember: incident INC-42 is a checkout latency issue. Reply with exactly: noted.")
        async for message in client.receive_response():
            print_claude_message(message)
            if isinstance(message, ResultMessage) and message.total_cost_usd is not None:
                ui.info(f"turn 1 estimated cost: ${message.total_cost_usd:.4f}")
        await client.query("Which incident did I mention, and which service? Answer in one short sentence.")
        async for message in client.receive_response():
            print_claude_message(message)
            if isinstance(message, ResultMessage):
                ui.info(f"final session_id={message.session_id} turns={message.num_turns}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    asyncio.run(live_demo() if args.live else offline_demo())


if __name__ == "__main__":
    main()
