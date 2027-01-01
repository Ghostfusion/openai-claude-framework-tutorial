"""Week 1 — OpenAI Agents SDK: first agent, function tools, structured output.

Official references:
- https://openai.github.io/openai-agents-python/quickstart/
- https://openai.github.io/openai-agents-python/tools/
- https://openai.github.io/openai-agents-python/agents/
- https://openai.github.io/openai-agents-python/testing/
"""

from __future__ import annotations

import argparse
import asyncio
import json
from typing import Any, Literal

from agents import Agent, RunConfig, Runner, function_tool
from agents.testing import ScriptedModel, assistant_message, function_call
from pydantic import BaseModel

from tutorial_kit import env, providers, ui
from week_01_foundations.service_data import lookup_owner, lookup_status

INSTRUCTIONS = (
    "You are Lumen's operations helper. Answer questions about the fictional "
    "checkout, payments, and search services. Use the provided tools instead of "
    "guessing owners or status; if a service is unknown, say so and list the "
    "known services."
)


@function_tool
def lookup_service_owner(service: str) -> str:
    """Return the on-call owner for a fictional Lumen service."""
    return lookup_owner(service)


@function_tool
def get_service_status(service: str) -> str:
    """Return the current status of a fictional Lumen service."""
    return lookup_status(service)


class IncidentSummary(BaseModel):
    """Typed summary the downstream ticketing system can store."""

    service: str
    severity: Literal["low", "medium", "high"]
    owner: str
    next_action: str


def build_basic_agent(*, model: Any = None) -> Agent:
    """Create the Week 1 OpenAI agent. ``model=None`` uses the SDK default."""
    return Agent(
        name="Lumen operations helper",
        instructions=INSTRUCTIONS,
        tools=[lookup_service_owner, get_service_status],
        model=model,
    )


def build_structured_agent(*, model: Any = None) -> Agent:
    """Create an agent constrained to return an ``IncidentSummary``."""
    return Agent(
        name="Incident summarizer",
        instructions=(
            INSTRUCTIONS
            + " When asked to summarize an incident, return the requested "
            "IncidentSummary fields and keep next_action to one sentence."
        ),
        tools=[lookup_service_owner, get_service_status],
        output_type=IncidentSummary,
        model=model,
    )


async def offline_demo() -> None:
    """Exercise the real Runner + tool pipeline against a scripted model (no API key)."""
    ui.section("OpenAI Agents SDK — offline tool loop (ScriptedModel)")
    tool_script = ScriptedModel(
        [
            [function_call("get_service_status", {"service": "checkout"}, call_id="call_status_1")],
            [assistant_message("Checkout is degraded: p99 latency 3.2s with a 4.1% error rate.")],
        ]
    )
    agent = build_basic_agent(model=tool_script)
    result = await Runner.run(
        agent,
        "How is checkout doing right now?",
        run_config=RunConfig(tracing_disabled=True),
    )
    ui.ok(f"final_output: {result.final_output}")
    assert tool_script.last_call is not None, "expected a second model call after the tool ran"
    ui.info(f"model calls: {len(tool_script.calls)}")
    ui.info(f"tool output fed back to the second call: {'degraded' in json.dumps(tool_script.last_call.input).lower()}")
    use = result.context_wrapper.usage
    ui.info(f"usage: requests={use.requests} total_tokens={use.total_tokens}")
    tool_script.assert_complete()

    ui.section("OpenAI Agents SDK — typed output (Structured Outputs)")
    summary_script = ScriptedModel(
        [
            [
                assistant_message(
                    json.dumps(
                        {
                            "service": "checkout",
                            "severity": "high",
                            "owner": "Payments Platform (on-call: Priya)",
                            "next_action": "Inspect the database connection pool before approving a restart.",
                        }
                    )
                )
            ]
        ]
    )
    summary_agent = build_structured_agent(model=summary_script)
    summary_result = await Runner.run(
        summary_agent,
        "Summarize incident INC-42: checkout p99 latency is 3.2s and errors are elevated.",
        run_config=RunConfig(tracing_disabled=True),
    )
    assert isinstance(summary_result.final_output, IncidentSummary), "output_type must validate"
    ui.ok(f"final_output type: {type(summary_result.final_output).__name__}")
    ui.info(f"typed value: {summary_result.final_output.model_dump()}")
    summary_script.assert_complete()


async def live_demo() -> None:
    """Call the real OpenAI API. Requires OPENAI_API_KEY (or compatible base URL)."""
    env.require_openai_auth()
    model = providers.openai_live_model()
    config = RunConfig(tracing_disabled=providers.openai_tracing_disabled())
    ui.section("OpenAI Agents SDK — live first agent + tools")
    agent = build_basic_agent(model=model)
    result = await Runner.run(
        agent,
        "Who owns checkout, and what is its current status?",
        run_config=config,
    )
    ui.ok(f"final_output: {result.final_output}")
    use = result.context_wrapper.usage
    ui.info(f"usage: requests={use.requests} input={use.input_tokens} output={use.output_tokens}")

    ui.section("OpenAI Agents SDK — live typed output")
    structured_agent = build_structured_agent(model=model)
    structured = await Runner.run(
        structured_agent,
        "Summarize incident INC-42: checkout p99 latency is 3.2s and its error rate is 4.1%.",
        run_config=config,
    )
    ui.ok(f"typed value: {structured.final_output}")
    if isinstance(structured.final_output, IncidentSummary):
        ui.info(f"serialized for downstream systems: {structured.final_output.model_dump_json()}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="use the real OpenAI API")
    args = parser.parse_args()
    asyncio.run(live_demo() if args.live else offline_demo())


if __name__ == "__main__":
    main()
