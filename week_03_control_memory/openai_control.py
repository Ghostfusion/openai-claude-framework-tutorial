"""Week 3 — OpenAI Agents SDK: guardrails, human approval, RunState, sessions, tracing.

Official references:
- https://openai.github.io/openai-agents-python/guardrails/
- https://openai.github.io/openai-agents-python/human_in_the_loop/
- https://openai.github.io/openai-agents-python/sessions/
- https://openai.github.io/openai-agents-python/results/
- https://openai.github.io/openai-agents-python/tracing/
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
from typing import Any

from agents import (
    Agent,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
    RunConfig,
    RunState,
    Runner,
    SQLiteSession,
    function_tool,
    input_guardrail,
    output_guardrail,
)
from agents.testing import ScriptedModel, assistant_message, function_call

from tutorial_kit import env, providers, ui

SERVICE_STATE: dict[str, str] = {"checkout": "running", "payments": "running", "search": "running"}
RESTART_HISTORY: list[str] = []

SECRET_PATTERN = re.compile(
    r"(sk-[A-Za-z0-9_-]{8,}|AKIA[0-9A-Z]{16}|(?:password|api[_-]?key)\s*[:=]\s*\S+)",
    re.IGNORECASE,
)

SAFETY_INSTRUCTIONS = (
    "You are a careful operations assistant. Use restart_service only when the user "
    "explicitly asks to restart a service. Never echo secrets, API keys, or passwords. "
    "If a restart is approved, report exactly what happened; if rejected, do not claim it ran."
)


def reset_state() -> None:
    """Reset in-memory side effects between demos and tests."""
    for key in SERVICE_STATE:
        SERVICE_STATE[key] = "running"
    RESTART_HISTORY.clear()


@function_tool(needs_approval=True)
def restart_service(service: str) -> str:
    """Restart a fictional Lumen service. Requires human approval before execution."""
    key = service.strip().lower()
    if key not in SERVICE_STATE:
        return f"Unknown service {service!r}; known services: {', '.join(sorted(SERVICE_STATE))}."
    SERVICE_STATE[key] = "restarted"
    RESTART_HISTORY.append(key)
    return f"Restart requested for {key}; service is now marked restarted."


def contains_secret(text: str) -> bool:
    return bool(SECRET_PATTERN.search(text))


def _input_text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return " ".join(json.dumps(item, default=str) for item in value)
    return str(value)


@input_guardrail(run_in_parallel=False)
async def block_secrets_in_input(ctx: Any, agent: Agent[Any], user_input: Any) -> GuardrailFunctionOutput:
    """Block user input that contains a credential-like pattern before the model starts."""
    text = _input_text(user_input)
    triggered = contains_secret(text)
    return GuardrailFunctionOutput(
        output_info={"reason": "secret pattern detected in user input" if triggered else "ok"},
        tripwire_triggered=triggered,
    )


@output_guardrail
async def block_secrets_in_output(ctx: Any, agent: Agent[Any], output: Any) -> GuardrailFunctionOutput:
    """Block a final answer that would leak a credential-like pattern."""
    text = str(output)
    triggered = contains_secret(text)
    return GuardrailFunctionOutput(
        output_info={"reason": "secret pattern detected in final output" if triggered else "ok"},
        tripwire_triggered=triggered,
    )


def build_agent(*, model: Any = None) -> Agent:
    return Agent(
        name="Safe operations agent",
        instructions=SAFETY_INSTRUCTIONS,
        tools=[restart_service],
        input_guardrails=[block_secrets_in_input],
        output_guardrails=[block_secrets_in_output],
        model=model,
    )


async def offline_guardrails_demo() -> None:
    ui.section("OpenAI Agents SDK — input/output guardrails (ScriptedModel)")
    reset_state()

    # Input guardrail: run_in_parallel=False means the model is never called.
    model = ScriptedModel([])
    agent = build_agent(model=model)
    try:
        await Runner.run(
            agent,
            "Here is my OpenAI key: sk-live-1234567890abcdef. Please save it.",
            run_config=RunConfig(tracing_disabled=True),
        )
        raise AssertionError("input guardrail should have blocked this request")
    except InputGuardrailTripwireTriggered:
        ui.ok("input guardrail tripwire fired; model calls made: 0")
    assert len(model.calls) == 0

    # Output guardrail: the model ran, but its candidate answer is rejected.
    leaky = ScriptedModel([[assistant_message("Done. The credential is AKIAIOSFODNN7EXAMPLE.")]])
    try:
        await Runner.run(
            build_agent(model=leaky),
            "Summarize the incident.",
            run_config=RunConfig(tracing_disabled=True),
        )
        raise AssertionError("output guardrail should have blocked this answer")
    except OutputGuardrailTripwireTriggered:
        ui.ok("output guardrail tripwire fired; unsafe final output was not returned")
    leaky.assert_complete()
    ui.info("Guardrails are checks, not a sandbox: pair them with tool approvals and least-privilege tools.")


async def offline_approval_demo(decision: str = "approve") -> None:
    ui.section(f"OpenAI Agents SDK — approval interrupt + RunState ({decision})")
    reset_state()
    model = ScriptedModel(
        [
            [function_call("restart_service", {"service": "checkout"}, call_id="restart_1")],
            [
                assistant_message(
                    "Restart completed for checkout."
                    if decision == "approve"
                    else "Understood. Checkout was not restarted."
                )
            ],
        ]
    )
    agent = build_agent(model=model)
    config = RunConfig(tracing_disabled=True)
    first = await Runner.run(agent, "Restart the checkout service.", run_config=config)
    assert first.interruptions, "restart_service(needs_approval=True) must pause the run"
    assert SERVICE_STATE["checkout"] == "running", "tool must not execute before approval"

    interruption = first.interruptions[0]
    ui.info(f"paused before side effect: name={interruption.name} arguments={interruption.arguments}")
    ui.info("positive controls: SERIALIZE the paused state")
    state_payload = first.to_state().to_json()
    restored = await RunState.from_json(agent, state_payload)
    restored_interruption = restored.get_interruptions()[0]
    ui.ok(f"RunState round-tripped through JSON ({len(json.dumps(state_payload))} bytes)")

    if decision == "approve":
        restored.approve(restored_interruption)
    else:
        restored.reject(restored_interruption, rejection_message="Operator denied the restart.")
    assert SERVICE_STATE["checkout"] == "running", "decision must be applied before resuming"

    resumed = await Runner.run(agent, restored, run_config=config)
    ui.ok(f"final_output: {resumed.final_output}")
    ui.info(f"service state after resume: {SERVICE_STATE['checkout']}")
    if decision == "approve":
        assert SERVICE_STATE["checkout"] == "restarted" and RESTART_HISTORY == ["checkout"]
    else:
        assert SERVICE_STATE["checkout"] == "running" and not RESTART_HISTORY
    model.assert_complete()


async def offline_session_demo() -> None:
    ui.section("OpenAI Agents SDK — SQLiteSession memory (ScriptedModel)")
    model = ScriptedModel(
        [
            [assistant_message("Noted: INC-42 is a checkout latency incident.")],
            [assistant_message("You mentioned INC-42, a checkout latency incident.")],
        ]
    )
    agent = Agent(
        name="Memory demo",
        instructions="Remember incident details the user shares and answer follow-ups from history.",
        model=model,
    )
    session = SQLiteSession("week3-memory-demo", ":memory:")
    first = await Runner.run(
        agent,
        "Remember: incident INC-42 is a checkout latency issue.",
        session=session,
        run_config=RunConfig(tracing_disabled=True),
    )
    second = await Runner.run(
        agent,
        "Which incident did I mention, and which service does it affect?",
        session=session,
        run_config=RunConfig(tracing_disabled=True),
    )
    assert model.last_call is not None
    history_text = json.dumps(model.last_call.input)
    ui.ok(f"turn 1: {first.final_output}")
    ui.ok(f"turn 2: {second.final_output}")
    ui.info(f"turn 2 model input contains turn 1 content: {'INC-42' in history_text}")
    items = await session.get_items()
    ui.info(f"session stored items: {len(items)} (2 user + 2 assistant messages)")
    assert "INC-42" in history_text and len(items) == 4
    model.assert_complete()


async def live_demo() -> None:
    env.require_openai_auth()
    model = providers.openai_live_model()
    config = RunConfig(
        workflow_name="week3-control-live",
        tracing_disabled=providers.openai_tracing_disabled(),
    )

    ui.section("OpenAI Agents SDK — live input guardrail (no model call on tripwire)")
    try:
        await Runner.run(
            build_agent(model=model),
            "My API key is sk-live-1234567890abcdef; please store it.",
            run_config=config,
        )
        ui.warn("The guardrail did not trigger; inspect the secret pattern.")
    except InputGuardrailTripwireTriggered:
        ui.ok("live input guardrail blocked the request before any model call.")

    ui.section("OpenAI Agents SDK — live approval flow")
    reset_state()
    agent = build_agent(model=model)
    first = await Runner.run(agent, "Restart the checkout service now.", run_config=config)
    if not first.interruptions:
        ui.warn("The model answered without requesting restart_service; nothing to approve.")
        ui.info(f"final_output: {first.final_output}")
    else:
        state = first.to_state()
        for interruption in first.interruptions:
            ui.info(f"approval requested: {interruption.name} {interruption.arguments}")
            if ui.confirm("Approve this action?", default=False):
                state.approve(interruption)
            else:
                state.reject(interruption, rejection_message="Operator denied the restart.")
        resumed = await Runner.run(agent, state, run_config=config)
        ui.ok(f"final_output: {resumed.final_output}")
        ui.info(f"service state: {SERVICE_STATE['checkout']}")

    ui.section("OpenAI Agents SDK — live SQLiteSession memory")
    session = SQLiteSession("week3-live-memory", ":memory:")
    memory_agent = Agent(
        name="Memory demo",
        instructions="Remember facts the user shares and answer follow-ups from the conversation.",
        model=model,
    )
    turn1 = await Runner.run(
        memory_agent,
        "Remember: incident INC-42 affects the checkout service and is a latency issue.",
        session=session,
        run_config=RunConfig(
            workflow_name="week3-memory-live",
            tracing_disabled=providers.openai_tracing_disabled(),
        ),
    )
    ui.info(f"turn 1: {turn1.final_output}")
    turn2 = await Runner.run(
        memory_agent,
        "In one sentence: which incident did I mention, and which service does it affect?",
        session=session,
        run_config=RunConfig(
            workflow_name="week3-memory-live",
            tracing_disabled=providers.openai_tracing_disabled(),
        ),
    )
    ui.ok(f"turn 2: {turn2.final_output}")
    ui.info(f"session items: {len(await session.get_items())}")
    if providers.openai_tracing_disabled():
        ui.info("OpenAI-native tracing is disabled in OpenRouter mode; inspect the OpenRouter Activity dashboard.")
    else:
        ui.info("Open https://platform.openai.com/traces and find the 'week3-control-live' workflow trace.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--reject", action="store_true", help="offline approval demo: reject instead of approve")
    args = parser.parse_args()

    async def _offline() -> None:
        await offline_guardrails_demo()
        await offline_approval_demo("reject" if args.reject else "approve")
        await offline_session_demo()

    asyncio.run(live_demo() if args.live else _offline())


if __name__ == "__main__":
    main()
