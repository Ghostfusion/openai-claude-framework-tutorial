"""Week 2 tests: orchestration and MCP without API keys."""

from __future__ import annotations

import asyncio

from agents import RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message, function_call

from week_02_orchestration import claude_orchestration, openai_orchestration


def test_openai_handoff_transfers_ownership_to_specialist() -> None:
    async def scenario() -> None:
        model = ScriptedModel(
            [
                [function_call("transfer_to_network_specialist", {}, call_id="handoff_1")],
                [assistant_message("Network specialist here: pool exhaustion is the likely cause.")],
            ]
        )
        triage = openai_orchestration.build_triage_agent(model=model)
        result = await Runner.run(
            triage,
            "Checkout is slow; is it DNS?",
            run_config=RunConfig(tracing_disabled=True),
        )
        assert result.final_output.startswith("Network specialist")
        assert result.last_agent.name == "Network specialist"
        assert model.first_call is not None
        assert any(h.tool_name == "transfer_to_network_specialist" for h in model.first_call.handoffs)
        assert len(model.calls) == 2
        model.assert_complete()

    asyncio.run(scenario())


def test_openai_agents_as_tools_nested_specialist_returns_to_manager() -> None:
    async def scenario() -> None:
        model = ScriptedModel(
            [
                [function_call("analyze_logs", {"input": "pool waiting=41; db acquire timeout"}, call_id="tool_1")],
                [assistant_message("Nested analysis: connection-pool exhaustion.")],
                [assistant_message("Manager synthesis: connection-pool exhaustion; collect metrics before restart.")],
            ]
        )
        manager = openai_orchestration.build_manager_agent(model=model)
        result = await Runner.run(
            manager,
            "Analyze the log and propose next steps.",
            run_config=RunConfig(tracing_disabled=True),
        )
        assert result.final_output.startswith("Manager synthesis")
        assert result.last_agent.name == "Incident commander"
        assert len(model.calls) == 3
        model.assert_complete()

    asyncio.run(scenario())


def test_shared_stdio_mcp_server_lists_and_answers() -> None:
    async def scenario() -> None:
        server = openai_orchestration._mcp_server()
        async with server:
            tools = await server.list_tools()
            assert any(tool.name == "lookup_runbook" for tool in tools)
            result = await server.call_tool("lookup_runbook", {"service": "checkout"})
            text = " ".join(getattr(item, "text", "") for item in result.content).lower()
            assert "approval" in text and "pool" in text

    asyncio.run(scenario())


def test_claude_subagents_are_restricted_and_read_only() -> None:
    options = claude_orchestration.build_options()
    assert options.agents is not None
    assert set(options.agents) == {"log_analyst", "runbook_writer"}
    assert options.agents["log_analyst"].tools == ["Read", "Grep", "Glob"]
    assert options.agents["runbook_writer"].tools == ["Read", "Glob"]
    assert "Agent" in (options.allowed_tools or [])
    assert {"Bash", "Write", "Edit", "NotebookEdit"} <= set(options.disallowed_tools or [])
    servers = claude_orchestration.mcp_server_map(options)
    assert servers["ops"]["type"] == "sdk"
    assert servers["runbooks"]["type"] == "stdio"
    assert str(claude_orchestration.RUNBOOK_SERVER) in servers["runbooks"]["args"]
    assert options.setting_sources == []
    assert options.max_budget_usd == 0.75


def test_claude_custom_tool_handler_works_in_process() -> None:
    async def scenario() -> None:
        reply = await claude_orchestration.get_latency.handler({"service": "checkout"})
        assert "p99 3.2s" in reply["content"][0]["text"]

    asyncio.run(scenario())
