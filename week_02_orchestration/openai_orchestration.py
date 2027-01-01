"""Week 2 — OpenAI Agents SDK: handoffs, agents-as-tools, and MCP.

Official references:
- https://developers.openai.com/api/docs/guides/agents/orchestration.md
- https://openai.github.io/openai-agents-python/handoffs/
- https://openai.github.io/openai-agents-python/tools/#agents-as-tools
- https://openai.github.io/openai-agents-python/mcp/
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from typing import Any

from agents import Agent, RunConfig, Runner, function_tool
from agents.mcp import MCPServerStdio
from agents.testing import ScriptedModel, assistant_message, function_call

from tutorial_kit import env, providers, ui
from tutorial_kit.env import PROJECT_ROOT

RUNBOOK_SERVER = PROJECT_ROOT / "tutorial_kit" / "mcp_runbooks.py"

LATENCY = {
    "checkout": "checkout: p99 3.2s, pool waiting=41, error rate 4.1% (degraded)",
    "payments": "payments: p99 180ms, error rate 0.02% (healthy)",
    "search": "search: p99 240ms, error rate 0.05% (healthy)",
}


@function_tool
def fetch_latency(service: str) -> str:
    """Return a short latency and saturation snapshot for a fictional Lumen service."""
    key = service.strip().lower()
    return LATENCY.get(key, f"No latency snapshot for {service!r}; known services: {', '.join(sorted(LATENCY))}")


def build_triage_agent(*, model: Any = None) -> Agent:
    """Router that transfers ownership of the conversation with handoffs."""
    network_specialist = Agent(
        name="Network specialist",
        handoff_description="Use for latency, connection-pool, DNS, and connectivity symptoms.",
        instructions=(
            "You are a network and database-connectivity specialist. Diagnose latency "
            "and connection-pool symptoms. Call fetch_latency when you need current numbers. "
            "State the most likely bottleneck and one verification step."
        ),
        tools=[fetch_latency],
        model=model,
    )
    payments_specialist = Agent(
        name="Payments specialist",
        handoff_description="Use for refunds, chargebacks, and payment-processing questions.",
        instructions=(
            "You are a payments-processing specialist. Answer refund, chargeback, and "
            "settlement questions. If the issue is purely latency, ask for a network specialist."
        ),
        model=model,
    )
    return Agent(
        name="Operations triage",
        instructions=(
            "Route each operations question to the best specialist. Use a handoff when "
            "the specialist should own the rest of the conversation. Do not answer "
            "specialist questions yourself."
        ),
        handoffs=[network_specialist, payments_specialist],
        model=model,
    )


def build_manager_agent(*, model: Any = None) -> Agent:
    """Manager-style orchestration: specialists are bounded tools, manager keeps the reply."""
    log_analyst = Agent(
        name="Log analyst",
        instructions=(
            "Analyze the supplied log excerpt. Identify the strongest signal, quote the "
            "relevant line, and give a one-sentence root-cause hypothesis. Be concise."
        ),
        model=model,
    )
    runbook_writer = Agent(
        name="Runbook writer",
        instructions=(
            "Turn confirmed findings into 2-3 short, ordered verification or remediation "
            "steps. Do not invent services or log lines that were not supplied."
        ),
        model=model,
    )
    return Agent(
        name="Incident commander",
        instructions=(
            "You own the final answer. Call analyze_logs for the raw log analysis and "
            "write_runbook for remediation steps, then synthesize both into a short reply. "
            "You are responsible for the final response."
        ),
        tools=[
            log_analyst.as_tool(
                tool_name="analyze_logs",
                tool_description="Analyze a log excerpt and return a concise root-cause hypothesis.",
            ),
            runbook_writer.as_tool(
                tool_name="write_runbook",
                tool_description="Turn findings into a short numbered remediation checklist.",
            ),
        ],
        model=model,
    )


async def offline_handoff_demo() -> None:
    ui.section("OpenAI Agents SDK — handoff (specialist takes ownership)")
    model = ScriptedModel(
        [
            [function_call("transfer_to_network_specialist", {}, call_id="handoff_1")],
            [assistant_message("Network specialist: checkout is pool-bound, not DNS-bound. Verify pool waiting before a restart.")],
        ]
    )
    triage = build_triage_agent(model=model)
    result = await Runner.run(
        triage,
        "Checkout latency is 3.2s and error rate 4.1%. Is this DNS or the database?",
        run_config=RunConfig(tracing_disabled=True),
    )
    assert model.first_call is not None
    ui.ok(f"final_output: {result.final_output}")
    ui.info(f"last_agent: {result.last_agent.name}")
    ui.info(f"handoff surface offered to the router: {[h.tool_name for h in model.first_call.handoffs]}")
    ui.info(f"model calls: {len(model.calls)} (router -> specialist)")
    model.assert_complete()


async def offline_manager_demo() -> None:
    ui.section("OpenAI Agents SDK — agents-as-tools (manager keeps ownership)")
    model = ScriptedModel(
        [
            [
                function_call(
                    "analyze_logs",
                    {"input": "checkout pool active=49 idle=1 waiting=41; db acquire timeout after 2500ms"},
                    call_id="tool_1",
                )
            ],
            [assistant_message("Strongest signal: db acquire timeout with 41 waiters on checkout-db; likely connection-pool exhaustion.")],
            [
                assistant_message(
                    "Summary: connection-pool exhaustion on checkout-db. "
                    "Next steps: 1) capture pool metrics, 2) request approval before restarting checkout, 3) verify /health."
                )
            ],
        ]
    )
    manager = build_manager_agent(model=model)
    result = await Runner.run(
        manager,
        "Analyze this checkout log and propose next steps: pool waiting=41, db acquire timeout after 2500ms.",
        run_config=RunConfig(tracing_disabled=True),
    )
    ui.ok(f"final_output: {result.final_output}")
    ui.info(f"model calls: {len(model.calls)} (manager -> nested specialist -> manager synthesis)")
    ui.info(f"top-level agent that owns the answer: {result.last_agent.name}")
    model.assert_complete()


def _mcp_server() -> MCPServerStdio:
    return MCPServerStdio(
        params={
            "command": sys.executable,
            "args": [str(RUNBOOK_SERVER)],
        },
        name="runbooks",
        client_session_timeout_seconds=15,
    )


async def offline_mcp_demo() -> None:
    """Launch the shared stdio MCP server and call it through the SDK's MCP client."""
    ui.section("MCP — shared stdio runbook server (OpenAI MCP client)")
    async with _mcp_server() as server:
        tools = await server.list_tools()
        ui.info(f"MCP tools discovered: {[tool.name for tool in tools]}")
        result = await server.call_tool("lookup_runbook", {"service": "checkout"})
        text = " ".join(getattr(item, "text", "") for item in result.content)
        ui.ok(f"lookup_runbook('checkout'): {text}")
        assert "restart" in text.lower() and "approval" in text.lower(), "shared MCP server returned unexpected text"


async def live_handoff_demo() -> None:
    env.require_openai_auth()
    ui.section("OpenAI Agents SDK — live handoff")
    triage = build_triage_agent(model=providers.openai_live_model())
    result = await Runner.run(
        triage,
        "Checkout latency jumped to 3.2s with 4.1% errors and connection-pool waiters. "
        "Triage the incident and get to the most likely bottleneck.",
        run_config=RunConfig(tracing_disabled=providers.openai_tracing_disabled()),
    )
    ui.ok(f"final_output: {result.final_output}")
    ui.info(f"last_agent: {result.last_agent.name}")


async def live_mcp_demo() -> None:
    env.require_openai_auth()
    ui.section("OpenAI Agents SDK — live agent with stdio MCP server")
    async with _mcp_server() as server:
        agent = Agent(
            name="Runbook helper",
            instructions=(
                "Use the runbooks MCP server to answer operational questions. "
                "Quote the concrete pre-restart checks from the runbook."
            ),
            mcp_servers=[server],
            model=providers.openai_live_model(),
        )
        result = await Runner.run(
            agent,
            "Use the runbook to explain what to check before restarting the checkout service.",
            run_config=RunConfig(tracing_disabled=providers.openai_tracing_disabled()),
        )
        ui.ok(f"final_output: {result.final_output}")


async def offline_demo() -> None:
    await offline_handoff_demo()
    await offline_manager_demo()
    await offline_mcp_demo()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="run live handoff and MCP demos")
    args = parser.parse_args()
    if args.live:
        async def _both() -> None:
            await live_handoff_demo()
            await live_mcp_demo()
        asyncio.run(_both())
    else:
        asyncio.run(offline_demo())


if __name__ == "__main__":
    main()
