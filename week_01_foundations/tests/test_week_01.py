"""Week 1 tests: deterministic, offline, and fast."""

from __future__ import annotations

import asyncio
import json

from agents import RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message, function_call

from week_01_foundations import claude_basics, openai_basics
from week_01_foundations.service_data import lookup_owner, lookup_status


def test_service_data_is_deterministic() -> None:
    assert "Priya" in lookup_owner(" Checkout ")
    assert "Unknown service" in lookup_owner("unknown")
    assert "degraded" in lookup_status("checkout")
    assert "Unknown service" in lookup_status("unknown")


def test_openai_tool_loop_runs_real_runner_pipeline() -> None:
    async def scenario() -> None:
        model = ScriptedModel(
            [
                [function_call("get_service_status", {"service": "checkout"}, call_id="call_1")],
                [assistant_message("Checkout is degraded.")],
            ]
        )
        agent = openai_basics.build_basic_agent(model=model)
        result = await Runner.run(
            agent,
            "How is checkout?",
            run_config=RunConfig(tracing_disabled=True),
        )
        assert result.final_output == "Checkout is degraded."
        assert len(model.calls) == 2
        assert model.last_call is not None
        assert "degraded" in json.dumps(model.last_call.input).lower()
        model.assert_complete()

    asyncio.run(scenario())


def test_openai_structured_output_returns_typed_model() -> None:
    async def scenario() -> None:
        payload = {
            "service": "checkout",
            "severity": "high",
            "owner": "Payments Platform (on-call: Priya)",
            "next_action": "Inspect the connection pool.",
        }
        model = ScriptedModel([[assistant_message(json.dumps(payload))]])
        agent = openai_basics.build_structured_agent(model=model)
        result = await Runner.run(
            agent,
            "Summarize INC-42.",
            run_config=RunConfig(tracing_disabled=True),
        )
        assert isinstance(result.final_output, openai_basics.IncidentSummary)
        assert result.final_output.severity == "high"
        model.assert_complete()

    asyncio.run(scenario())


def test_claude_custom_tools_are_in_process_mcp_server() -> None:
    async def scenario() -> None:
        owner = await claude_basics.lookup_service_owner.handler({"service": "checkout"})
        status = await claude_basics.get_service_status.handler({"service": "checkout"})
        assert "Priya" in owner["content"][0]["text"]
        assert "degraded" in status["content"][0]["text"]

    asyncio.run(scenario())
    assert claude_basics.ops_server["type"] == "sdk"
    assert claude_basics.ops_server["name"] == "ops"
    assert [tool.name for tool in [claude_basics.lookup_service_owner, claude_basics.get_service_status]] == [
        "lookup_service_owner",
        "get_service_status",
    ]


def test_claude_options_preapprove_only_read_only_mcp_tools_and_isolate_settings() -> None:
    options = claude_basics.build_options()
    assert options.setting_sources == []
    assert options.permission_mode == "default"
    assert options.allowed_tools == [
        "mcp__ops__lookup_service_owner",
        "mcp__ops__get_service_status",
    ]
    servers = claude_basics.mcp_server_map(options)
    assert "ops" in servers
    schema = claude_basics.output_schema(options)
    assert schema["type"] == "object"
    assert {"service", "severity", "owner", "next_action"} <= set(schema["properties"])
    assert options.max_turns == 6
