"""Week 3 interactive lab: guardrails, approvals, permissions, hooks, and sessions."""

from __future__ import annotations

import argparse
import asyncio

from tutorial_kit import env, ui
from week_03_control_memory import claude_control, openai_control

QUIZ = [
    {
        "question": "What happens when an OpenAI input guardrail has tripwire_triggered=True?",
        "options": {
            "A": "The run raises InputGuardrailTripwireTriggered and the final answer is withheld",
            "B": "The SDK silently retries with a different model",
            "C": "The guardrail output replaces the user prompt",
        },
        "answer": "A",
        "explanation": "With run_in_parallel=False the main agent never starts; with the default parallel mode it may already have spent tokens/tools before cancellation.",
    },
    {
        "question": "How do you continue an OpenAI run paused by needs_approval=True?",
        "options": {
            "A": "Call Runner.run(agent, 'yes') as a brand-new user turn",
            "B": "Approve/reject each interruption on result.to_state() (optionally round-trip it through JSON), then call Runner.run(agent, state)",
            "C": "Delete the session and recreate the agent",
        },
        "answer": "B",
        "explanation": "Approvals are paused runs, not new turns. The state preserves the interrupted tool call and run history.",
    },
    {
        "question": "In the Claude Agent SDK, what does allowed_tools do?",
        "options": {
            "A": "It pre-approves matching tool calls; it does not remove unlisted tools from the model's toolset",
            "B": "It is the only way to hide tools from Claude",
            "C": "It defines MCP server connection settings",
        },
        "answer": "A",
        "explanation": "Use disallowed_tools or the tools list for availability limits. Current docs stress that auto-approved calls skip can_use_tool.",
    },
    {
        "question": "Where does a programmatic PreToolUse hook run, and what can it do?",
        "options": {
            "A": "Inside Claude's model; it edits the model weights",
            "B": "In your application process; it can return permissionDecision='deny', allow, ask, or defer, and modify input",
            "C": "Only in the CLI, never in the SDK",
        },
        "answer": "B",
        "explanation": "Hooks intercept the lifecycle before permissions and tool execution. A PreToolUse deny applies even in bypassPermissions mode.",
    },
    {
        "question": "Which statement about Claude Agent SDK cost fields is correct?",
        "options": {
            "A": "total_cost_usd is authoritative billing data you can invoice customers with",
            "B": "total_cost_usd is a client-side estimate from a bundled price table; use it for development insight, not billing",
            "C": "Claude never reports token usage to the SDK",
        },
        "answer": "B",
        "explanation": "The docs warn that estimates can drift with pricing changes, unknown models, or billing rules. result.usage undercounts subagent tokens; model_usage includes the tree.",
    },
]


def compare() -> None:
    ui.section("Control surfaces compared")
    ui.info("OpenAI input/output guardrails: registered on Agent; tripwire raises typed exceptions before the final answer leaves the run.")
    ui.info("OpenAI tool approval: needs_approval on tools; pauses the run; RunState approves/rejects and resumes the exact call.")
    ui.info("Claude permissions: layered decision order (hooks -> deny -> ask -> mode -> allow -> can_use_tool); allowed_tools pre-approves.")
    ui.info("Claude hooks: PreToolUse can deny/modify; PostToolUse can audit or add context; Stop/PreCompact/Subagent hooks cover lifecycle.")
    ui.info("Memory: OpenAI has pluggable Session implementations (SQLiteSession built in); Claude persists sessions to disk and resumes/forks by session_id or continue.")
    ui.info("Observability: OpenAI traces to the Traces dashboard by default; Claude emits OpenTelemetry from the CLI when configured.")


async def _openai_guardrails() -> None:
    await openai_control.offline_guardrails_demo()


async def _openai_approval(decision: str) -> None:
    await openai_control.offline_approval_demo(decision)


async def _openai_session() -> None:
    await openai_control.offline_session_demo()


async def _claude_offline() -> None:
    await claude_control.offline_demo()


async def _live_openai() -> None:
    try:
        await openai_control.live_demo()
    except env.MissingCredentialError as exc:
        ui.warn(str(exc))


async def _live_claude() -> None:
    try:
        await claude_control.live_demo()
    except env.MissingCredentialError as exc:
        ui.warn(str(exc))


def run_offline() -> int:
    async def _all() -> None:
        await openai_control.offline_guardrails_demo()
        await openai_control.offline_approval_demo("approve")
        await openai_control.offline_approval_demo("reject")
        await openai_control.offline_session_demo()
        await claude_control.offline_demo()

    asyncio.run(_all())
    ui.section("Week 3 offline check complete")
    ui.ok("Guardrails, approvals, RunState JSON, SQLiteSession, hooks, and permission callbacks all worked offline.")
    return 0


def run_live() -> int:
    available = False
    if env.has_openai_auth():
        asyncio.run(_live_openai())
        available = True
    else:
        ui.warn("OpenAI live demo skipped: set OPENAI_API_KEY.")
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
        "Week 3 — Control, safety, memory, and cost",
        [
            ("Offline: OpenAI input/output guardrails", lambda: asyncio.run(_openai_guardrails())),
            ("Offline: OpenAI approval interrupt (approve)", lambda: asyncio.run(_openai_approval("approve"))),
            ("Offline: OpenAI approval interrupt (reject)", lambda: asyncio.run(_openai_approval("reject"))),
            ("Offline: OpenAI SQLiteSession memory", lambda: asyncio.run(_openai_session())),
            ("Offline: Claude hooks, permissions, and write tool", lambda: asyncio.run(_claude_offline())),
            ("Live: OpenAI guardrails + approvals + session", lambda: asyncio.run(_live_openai())),
            ("Live: Claude hooks + approvals + session", lambda: asyncio.run(_live_claude())),
            ("Compare the control surfaces", compare),
            ("Checkpoint quiz", lambda: ui.run_quiz(QUIZ)),
        ],
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
