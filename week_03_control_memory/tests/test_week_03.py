"""Week 3 tests: safety controls, hook behavior, approval flow, and memory."""

from __future__ import annotations

import asyncio
import json

import pytest
from agents import (
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
    RunConfig,
    RunState,
    Runner,
    SQLiteSession,
)
from agents.testing import ScriptedModel, assistant_message, function_call
from claude_agent_sdk import ToolPermissionContext

from week_03_control_memory import claude_control, openai_control


def test_openai_input_guardrail_blocks_before_model_call() -> None:
    async def scenario() -> None:
        openai_control.reset_state()
        model = ScriptedModel([])
        agent = openai_control.build_agent(model=model)
        with pytest.raises(InputGuardrailTripwireTriggered):
            await Runner.run(
                agent,
                "My password=supersecret123 please remember it.",
                run_config=RunConfig(tracing_disabled=True),
            )
        assert len(model.calls) == 0

    asyncio.run(scenario())


def test_openai_output_guardrail_blocks_leaked_secret() -> None:
    async def scenario() -> None:
        model = ScriptedModel([[assistant_message("Leaked key: AKIAIOSFODNN7EXAMPLE")]])
        agent = openai_control.build_agent(model=model)
        with pytest.raises(OutputGuardrailTripwireTriggered):
            await Runner.run(agent, "Summarize the incident.", run_config=RunConfig(tracing_disabled=True))
        model.assert_complete()

    asyncio.run(scenario())


@pytest.mark.parametrize(
    ("decision", "expected_state", "expected_history"),
    [("approve", "restarted", ["checkout"]), ("reject", "running", [])],
)
def test_openai_approval_state_roundtrip_and_side_effect_boundary(
    decision: str, expected_state: str, expected_history: list[str]
) -> None:
    async def scenario() -> None:
        openai_control.reset_state()
        model = ScriptedModel(
            [
                [function_call("restart_service", {"service": "checkout"}, call_id="restart_1")],
                [assistant_message("Finished.")],
            ]
        )
        agent = openai_control.build_agent(model=model)
        config = RunConfig(tracing_disabled=True)

        first = await Runner.run(agent, "Restart checkout.", run_config=config)
        assert len(first.interruptions) == 1
        assert openai_control.SERVICE_STATE["checkout"] == "running"
        assert openai_control.RESTART_HISTORY == []

        # Persist paused state through JSON; deserialize and decide on the restored state.
        restored = await RunState.from_json(agent, first.to_state().to_json())
        interruption = restored.get_interruptions()[0]
        assert interruption.tool_name == "restart_service"
        assert json.loads(interruption.arguments) == {"service": "checkout"}
        if decision == "approve":
            restored.approve(interruption)
        else:
            restored.reject(interruption, rejection_message="Denied by test.")
        assert openai_control.SERVICE_STATE["checkout"] == "running"

        resumed = await Runner.run(agent, restored, run_config=config)
        assert resumed.final_output == "Finished."
        assert openai_control.SERVICE_STATE["checkout"] == expected_state
        assert openai_control.RESTART_HISTORY == expected_history
        model.assert_complete()

    asyncio.run(scenario())


def test_openai_sqlite_session_carries_history_into_next_turn() -> None:
    async def scenario() -> None:
        model = ScriptedModel([[assistant_message("Noted.")], [assistant_message("INC-42, checkout.")]])
        agent = openai_control.Agent(
            name="Memory test",
            instructions="Remember.",
            model=model,
        )
        session = SQLiteSession("week3-test", ":memory:")
        await Runner.run(agent, "Remember INC-42 is a checkout issue.", session=session, run_config=RunConfig(tracing_disabled=True))
        await Runner.run(agent, "What did I mention?", session=session, run_config=RunConfig(tracing_disabled=True))
        assert model.last_call is not None
        assert "INC-42" in json.dumps(model.last_call.input)
        items = await session.get_items()
        assert len(items) == 4
        model.assert_complete()

    asyncio.run(scenario())


def test_claude_pre_tool_use_hook_denies_env_on_all_path_styles() -> None:
    async def scenario() -> None:
        for path in (".env", "C:\\project\\.env", "/tmp/app/.env.local", "config/secrets/prod.json"):
            result = await claude_control.protect_sensitive_files(
                {"hook_event_name": "PreToolUse", "tool_name": "Write", "tool_input": {"file_path": path}},
                "tool_1",
                None,
            )
            assert result["hookSpecificOutput"]["permissionDecision"] == "deny", path

        for path in ("notes/incident-42.md", ".env.example"):
            result = await claude_control.protect_sensitive_files(
                {"hook_event_name": "PreToolUse", "tool_name": "Write", "tool_input": {"file_path": path}},
                "tool_2",
                None,
            )
            assert result == {}, path

    asyncio.run(scenario())


def test_claude_can_use_tool_callback_allow_and_deny() -> None:
    async def scenario() -> None:
        context = ToolPermissionContext()
        args = {"filename": "incident-42.md", "content": "A short note."}
        allow_cb = claude_control.make_approval_callback(lambda _: True)
        deny_cb = claude_control.make_approval_callback(lambda _: False)
        allowed = await allow_cb("mcp__ops__write_incident_note", args, context)
        denied = await deny_cb("mcp__ops__write_incident_note", args, context)
        assert allowed.behavior == "allow"
        assert getattr(allowed, "updated_input", None) == args
        assert denied.behavior == "deny"
        assert getattr(denied, "message", "")

    asyncio.run(scenario())


def test_claude_custom_write_tool_is_confined_to_workspace() -> None:
    async def scenario() -> None:
        unsafe = await claude_control.write_incident_note.handler({"filename": "../escape.txt", "content": "nope"})
        assert unsafe.get("isError") is True
        protected = await claude_control.write_incident_note.handler({"filename": ".env", "content": "SECRET=x"})
        assert protected.get("isError") is True

        target = claude_control.WORKSPACE_DIR / "test-note-week3.md"
        try:
            written = await claude_control.write_incident_note.handler(
                {"filename": target.name, "content": "week 3 write test"}
            )
            assert not written.get("isError")
            assert target.read_text(encoding="utf-8") == "week 3 write test"
        finally:
            target.unlink(missing_ok=True)

    asyncio.run(scenario())


def test_claude_options_set_default_deny_and_hooks() -> None:
    options = claude_control.build_options(approval_callback=claude_control.make_approval_callback(lambda _: False))
    assert options.setting_sources == []
    assert options.allowed_tools == ["Read", "Glob", "Grep"]
    assert options.disallowed_tools == ["Bash"]
    assert options.permission_mode == "default"
    assert options.max_budget_usd == 0.50
    assert options.can_use_tool is not None
    assert options.hooks is not None
    assert set(options.hooks) == {"PreToolUse", "PostToolUse"}
    assert options.hooks["PreToolUse"][0].on_failure == "block"
    servers = claude_control.mcp_server_map(options)
    assert servers["ops"]["type"] == "sdk"
    # write_incident_note is intentionally not pre-approved: it must reach can_use_tool.
    assert "mcp__ops__write_incident_note" not in (options.allowed_tools or [])
