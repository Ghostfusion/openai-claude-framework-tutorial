"""Week 4 interactive lab: production practices and the incident-review capstone."""

from __future__ import annotations

import argparse
import asyncio

from tutorial_kit import env, ui
from week_04_production_capstone import claude_capstone, domain, openai_capstone

QUIZ = [
    {
        "question": "What is the main production testing boundary recommended for agent workflows?",
        "options": {
            "A": "Mock everything, including the SDK loop, and assert internal function calls",
            "B": "Use deterministic scripts at the model boundary (e.g., OpenAI ScriptedModel) to test your orchestration, tools, guardrails, and approvals; use live evals for model judgment",
            "C": "Only run live production traffic and watch dashboards",
        },
        "answer": "B",
        "explanation": "ScriptedModel runs the real Runner/tool/guardrail pipeline without API calls. It cannot tell you whether a real model chooses the right tool; evaluate that with live cases.",
    },
    {
        "question": "Which pair correctly describes default observability for the two SDKs?",
        "options": {
            "A": "OpenAI Agents SDK: built-in tracing to the Traces dashboard (disable per run or globally). Claude Agent SDK: OpenTelemetry exported by the Claude Code CLI when OTEL env vars are enabled.",
            "B": "Both export traces to Anthropic by default",
            "C": "Neither SDK emits any observability data",
        },
        "answer": "A",
        "explanation": "OpenAI tracing is on by default and can be disabled with RunConfig(tracing_disabled=True) or OPENAI_AGENTS_DISABLE_TRACING=1. Claude telemetry is off until enabled with CLAUDE_CODE_ENABLE_TELEMETRY=1 and exporter variables.",
    },
    {
        "question": "How should you treat cost figures from the two SDKs in production?",
        "options": {
            "A": "Both are authoritative invoices",
            "B": "OpenAI provides token usage on the result context; Claude's total_cost_usd is a client-side estimate. Reconcile with authoritative billing data before financial decisions.",
            "C": "Cost information is only available for OpenAI",
        },
        "answer": "B",
        "explanation": "Claude docs explicitly warn total_cost_usd is a local estimate from a bundled price table; usage can undercount subagents while model_usage includes the tree.",
    },
    {
        "question": "In the capstone, why is restart_service left out of Claude's allowed_tools and marked needs_approval=True in OpenAI?",
        "options": {
            "A": "To make the model slower",
            "B": "A visible/registered tool is not the same as an authorized side effect; the pause lets a human validate the exact action and its arguments before execution",
            "C": "Because restarting services is impossible otherwise",
        },
        "answer": "B",
        "explanation": "Both SDKs separate the tool surface from authorization. Approvals should bind to exact arguments and be re-checked if they change.",
    },
    {
        "question": "Which configuration most reduces host-configuration leakage for a Claude Agent SDK agent in a shared deployment?",
        "options": {
            "A": "setting_sources=[] plus a per-tenant cwd/config dir, a SessionStore, and egress controls",
            "B": "Leaving settingSources unset so defaults match the CLI",
            "C": "Setting permission_mode='bypassPermissions'",
        },
        "answer": "A",
        "explanation": "Host-level inputs can still load even with settingSources=[] (managed policy, ~/.claude.json, auto memory), so hosting docs recommend per-tenant filesystem/config isolation, SessionStore, and network controls.",
    },
]


def compare() -> None:
    ui.section("Production readiness comparison")
    ui.info("OpenAI Agents SDK: in-process Runner; choose providers/models; tracing dashboard; ScriptedModel offline tests; SQLite/Redis/... sessions; guardrails + approvals.")
    ui.info("Claude Agent SDK: subprocess per session; bundled Claude Code tools; permissions/hooks/can_use_tool; disk sessions + resume/fork + SessionStore; OTel via CLI env vars.")
    ui.info("OpenAI scaling unit: your application process (async tasks). Claude scaling unit: one CLI subprocess per active session; budget RAM and isolate cwd/config per tenant.")
    ui.info("Both: treat model output and retrieved content as untrusted; enforce permissions in application/tool boundaries; bind approvals to arguments; log decisions; cap turns and spend.")
    ui.info("Costs: OpenAI exposes result.context_wrapper.usage with per-request entries; Claude exposes usage/model_usage/total_cost_usd on ResultMessage (estimates for cost).")


async def _openai_offline() -> None:
    await openai_capstone.offline_capstone_demo()
    await openai_capstone.offline_guardrail_demo()


async def _claude_offline() -> None:
    await claude_capstone.offline_demo()


async def _openai_live() -> None:
    try:
        await openai_capstone.live_capstone()
    except env.MissingCredentialError as exc:
        ui.warn(str(exc))


async def _claude_live() -> None:
    try:
        await claude_capstone.live_capstone()
    except env.MissingCredentialError as exc:
        ui.warn(str(exc))


def run_offline() -> int:
    async def _all() -> None:
        await openai_capstone.offline_capstone_demo()
        await openai_capstone.offline_guardrail_demo()
        await claude_capstone.offline_demo()

    asyncio.run(_all())
    ui.section("Week 4 offline check complete")
    domain.reset_state()
    ui.ok("Capstone flow, approval boundary, typed report, guardrails, and Claude policy checks all passed offline.")
    return 0


def run_live() -> int:
    available = False
    if env.has_openai_auth():
        asyncio.run(_openai_live())
        available = True
    else:
        ui.warn("OpenAI capstone skipped: set OPENAI_API_KEY.")
    if env.has_anthropic_auth():
        asyncio.run(_claude_live())
        available = True
    else:
        ui.warn("Claude capstone skipped: set ANTHROPIC_API_KEY (or a cloud-provider configuration).")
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
        "Week 4 — Production practices and incident-review capstone",
        [
            ("Offline: OpenAI capstone + guardrails", lambda: asyncio.run(_openai_offline())),
            ("Offline: Claude capstone policy + schema + approval", lambda: asyncio.run(_claude_offline())),
            ("Live: OpenAI capstone (needs credentials)", lambda: asyncio.run(_openai_live())),
            ("Live: Claude capstone (needs credentials)", lambda: asyncio.run(_claude_live())),
            ("Compare production readiness", compare),
            ("Final quiz", lambda: ui.run_quiz(QUIZ)),
        ],
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
