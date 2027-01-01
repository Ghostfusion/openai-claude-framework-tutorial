"""Five-day, 40-hour study plan for Week 1 — Foundations."""

from __future__ import annotations

from tutorial_kit.lesson_plan import (
    LessonSource,
    StudyBlock,
    StudyDay,
    WeekLessonPlan,
    md,
)

SOURCES = {
    "openai_intro": LessonSource("OpenAI Agents SDK — intro", "https://openai.github.io/openai-agents-python/"),
    "openai_agents": LessonSource("OpenAI Agents SDK — agents", "https://openai.github.io/openai-agents-python/agents/"),
    "openai_running": LessonSource("OpenAI Agents SDK — running agents", "https://openai.github.io/openai-agents-python/running_agents/"),
    "openai_results": LessonSource("OpenAI Agents SDK — results", "https://openai.github.io/openai-agents-python/results/"),
    "openai_streaming": LessonSource("OpenAI Agents SDK — streaming", "https://openai.github.io/openai-agents-python/streaming/"),
    "openai_tools": LessonSource("OpenAI Agents SDK — tools", "https://openai.github.io/openai-agents-python/tools/"),
    "openai_models": LessonSource("OpenAI Agents SDK — models", "https://openai.github.io/openai-agents-python/models/"),
    "openai_testing": LessonSource("OpenAI Agents SDK — testing", "https://openai.github.io/openai-agents-python/testing/"),
    "openai_usage": LessonSource("OpenAI Agents SDK — usage", "https://openai.github.io/openai-agents-python/usage/"),
    "openai_guide": LessonSource("OpenAI Agents guide", "https://developers.openai.com/api/docs/guides/agents/sdk"),
    "claude_overview": LessonSource("Claude Agent SDK — overview", "https://code.claude.com/docs/en/agent-sdk/overview"),
    "claude_quickstart": LessonSource("Claude Agent SDK — quickstart", "https://code.claude.com/docs/en/agent-sdk/quickstart"),
    "claude_loop": LessonSource("Claude Agent SDK — how the agent loop works", "https://code.claude.com/docs/en/agent-sdk/agent-loop"),
    "claude_python": LessonSource("Claude Agent SDK — Python reference", "https://code.claude.com/docs/en/agent-sdk/python"),
    "claude_tools": LessonSource("Claude Agent SDK — custom tools", "https://code.claude.com/docs/en/agent-sdk/custom-tools"),
    "claude_structured": LessonSource("Claude Agent SDK — structured outputs", "https://code.claude.com/docs/en/agent-sdk/structured-outputs"),
    "claude_features": LessonSource("Claude Code features in the SDK", "https://code.claude.com/docs/en/agent-sdk/claude-code-features"),
    "claude_streaming": LessonSource("Claude Agent SDK — stream responses", "https://code.claude.com/docs/en/agent-sdk/streaming-output"),
}

DAY_1 = StudyDay(
    day=1,
    title="Orientation and the first loop",
    focus="Why two agent SDKs produce different architectures from the same mental model.",
    outcomes=(
        "Run the offline Week 1 lab and explain every line of its top-level output.",
        "Trace an OpenAI turn through Agent, Runner, function tools, and ScriptedModel.",
        "Describe the Claude Agent SDK as a supervised Claude Code CLI session, not a thin chat wrapper.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="How to study eight hours without wasting them",
            minutes=60,
            body=md(
                """
                This course is built as **20 study days × 8 hours = 160 hours**. Each day uses the same rhythm:
                retrieve yesterday's ideas, read the official source, annotate the repo, build something, run the
                lab, then teach it back. The point is not to read more documentation; it is to convert official
                docs into working, testable code.

                Today is setup and orientation. Confirm your toolchain, inspect the folder map, and record a
                baseline answer to: *what actually runs the agent loop in each SDK?* You will correct that answer
                by the end of the day.
                """
            ),
            tasks=(
                "Run `uv sync` and `uv run python -m week_01_foundations.lab --offline` once to confirm the environment works.",
                "Create a notes file with three columns: OpenAI, Claude, Shared — keep it open all week.",
                "Write your current answer to: where does the agent loop live, and who executes tools?",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Primitives, runtimes, and the loop",
            minutes=90,
            body=md(
                """
                Read the [OpenAI Agents SDK intro](https://openai.github.io/openai-agents-python/) and
                [agents guide](https://openai.github.io/openai-agents-python/agents/), then the
                [Claude Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview) and
                [agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop).

                **OpenAI Agents SDK:** an `Agent` is configuration (instructions, tools, guardrails, handoffs,
                optional typed output). `Runner.run`, `run_sync`, or `run_streamed` runs the loop inside your
                Python process: call the model, execute tool calls, follow handoffs, validate outputs, and repeat
                until a final answer, interruption, or error. The Responses API is the default transport, but the
                SDK also supports model/provider adapters such as the Chat Completions adapter.

                **Claude Agent SDK:** the SDK spawns and supervises the bundled Claude Code CLI over stdio. The
                CLI owns the loop, a shell, a working directory, built-in file/shell tools, permissions, hooks, and
                local JSONL session transcripts. Your process configures the session and consumes typed messages.
                That subprocess shape changes deployment, security, and state decisions later in the course.
                """
            ),
            tasks=(
                "Draw two boxes: `Your process → Runner → model/tools` and `Your process → CLI subprocess → model/tools`.",
                "List three consequences of the Claude CLI owning a working directory and local transcripts.",
                "Define these terms in your own words: tool, handoff, guardrail, session, trace.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Map the Week 1 repository",
            minutes=90,
            body=md(
                """
                Open the Week 1 folder side by side with the README. The shared business data lives in
                `service_data.py`: three fictional Lumen services with owners and statuses. Everything else is a
                wrapper around that data.

                - `openai_basics.py` defines `lookup_service_owner` and `get_service_status` with `@function_tool`,
                  builds a plain agent and a structured agent, then drives the real `Runner` with a
                  `ScriptedModel` in `offline_demo()`.
                - `claude_basics.py` defines the same two operations as async `@tool` handlers inside an
                  in-process MCP server, builds `ClaudeAgentOptions`, and checks the handler/options directly in
                  `offline_demo()`.
                - `lab.py` orchestrates the offline, live, compare, and quiz paths.
                """
            ),
            tasks=(
                "Annotate every import in `openai_basics.py` and `claude_basics.py` with one phrase describing its role.",
                "Find where `IncidentSummary` is reused in both SDKs and note how each SDK enforces it.",
                "Locate `assert_complete()` and explain what a missing step would mean.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Add a third tool to the OpenAI agent",
            minutes=120,
            body=md(
                """
                Extend the shared service data with a fictional deploy summary, then expose it through the
                OpenAI SDK. This is a small change on purpose: you are practicing the edit → schema → test loop
                before adding complexity.

                Add `recent_deploys(service: str) -> str` to `service_data.py` with deterministic text for
                `checkout`, `payments`, and `search`. Decorate a wrapper with `@function_tool`, include it in
                `build_basic_agent()`, and extend an `offline_demo()` script so the model requests the new tool
                before producing its final answer. A docstring and type hints are what the SDK turns into the
                model-visible schema, so write them for a reader.
                """
            ),
            tasks=(
                "Implement `recent_deploys` and the `@function_tool` wrapper.",
                "Script a call to the new tool and assert the final answer mentions the deploy text.",
                "Run `uv run pytest week_01_foundations/tests` and keep the new test passing.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Run, observe, and debug the offline path",
            minutes=60,
            body=md(
                """
                Run `uv run python -m week_01_foundations.lab --offline` from the repository root. Read the
                output before looking at the source again. For OpenAI, count model calls and notice that the real
                `Runner` validates arguments, executes the Python tool, feeds the tool result back, and finally
                validates `IncidentSummary`. For Claude, notice that offline mode calls `SdkMcpTool.handler`
                directly and inspects options: no CLI process and no model call happen.

                Then run the Week 1 tests with verbose output and write down exactly which layer each test
                protects: schema generation, tool behavior, policy, or wiring.
                """
            ),
            tasks=(
                "Record the offline output for both SDKs in your notes.",
                "Run `uv run pytest week_01_foundations/tests -v` and map each test to a layer.",
                "Introduce a temporary bad return type and observe which error appears; revert the change.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Teach-back and Day 2 setup",
            minutes=60,
            body=md(
                """
                Close the laptop for five minutes and explain the two runtimes aloud as if to a teammate: where
                the loop runs, where tools execute, who owns state, and why the offline paths prove different
                things. Then write a five-bullet summary and list one open question.

                Tomorrow you go deep on the OpenAI side: agent configuration, provider adapters, function-tool
                schemas, typed outputs, and result surfaces. Bring your open question and the third tool you
                added today.
                """
            ),
            tasks=(
                "Write a 5-bullet summary and one unanswered question.",
                "Explain why `ScriptedModel` proves orchestration but not model judgment.",
                "Skim the Day 2 sources once so tomorrow's reading is faster.",
            ),
        ),
    ),
    lab="uv run python -m week_01_foundations.lab --offline",
    checkpoint=(
        "What runs the agent loop in the OpenAI Agents SDK? In the Claude Agent SDK?",
        "Where do the Claude SDK's custom tools execute: in the CLI process, or in your Python process?",
        "What does the offline OpenAI path prove, and what can it not prove?",
    ),
    deliverable="A one-page runtime map plus the new `recent_deploys` OpenAI tool passing `pytest week_01_foundations/tests`.",
    sources=(
        SOURCES["openai_intro"],
        SOURCES["openai_agents"],
        SOURCES["openai_testing"],
        SOURCES["claude_overview"],
        SOURCES["claude_quickstart"],
    ),
)

DAY_2 = StudyDay(
    day=2,
    title="OpenAI SDK in depth",
    focus="Agents, models, function tools, typed outputs, and the Runner result surface.",
    outcomes=(
        "Configure an OpenAI agent with instructions, tools, model/provider routing, and `output_type`.",
        "Explain how `@function_tool` turns Python types and docstrings into a validated schema.",
        "Inspect `RunResult` fields and choose the right result surface for a next turn or a checkpoint.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Retrieve Day 1, then predict the API",
            minutes=60,
            body=md(
                """
                Without opening notes, sketch the OpenAI loop and name the object that holds configuration
                versus the object that executes. Then open the [agents guide](https://openai.github.io/openai-agents-python/agents/)
                and check your sketch. Note any differences between your mental model and the documented
                lifecycle: model call, tool calls, output validation, and completion.

                Keep the "Agent is configuration, Runner is execution" distinction fixed; most confusion in
                this week comes from asking an `Agent` to do something that belongs to `Runner` or the result.
                """
            ),
            tasks=(
                "Write the loop from memory before checking the docs.",
                "List every field you expect an `Agent` to accept.",
                "Predict what `result.final_output` is with and without `output_type`.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Agent configuration, models, and tool schemas",
            minutes=90,
            body=md(
                """
                Read [Agents](https://openai.github.io/openai-agents-python/agents/),
                [Models](https://openai.github.io/openai-agents-python/models/), and
                [Tools](https://openai.github.io/openai-agents-python/tools/).

                Key ideas to extract:

                - `Agent` carries `name`, `instructions`, `tools`, `mcp_servers`, `handoffs`, guardrails,
                  `output_type`, model settings, and a model override. Production code should choose its model
                  explicitly instead of relying on a moving default.
                - The SDK uses the Responses API by default for OpenAI models. The Chat Completions adapter
                  (`OpenAIChatCompletionsModel` + an `AsyncOpenAI` client) is the path this tutorial uses for
                  OpenRouter-compatible endpoints; other third-party adapters exist for LiteLLM and Any-LLM.
                - `@function_tool` builds a JSON schema from type hints, docstrings, and Pydantic models. The
                  function name and docstring are prompt surface, not just developer documentation.
                - Tools fall into hosted OpenAI tools (run on OpenAI's side), local function tools (run in your
                  process), MCP tools, and nested agents exposed as tools. Validating arguments is only half the
                  contract: return values become model-visible context too.
                """
            ),
            tasks=(
                "Write a one-paragraph rule for when to use Responses vs the Chat Completions adapter.",
                "Identify three pieces of a tool definition that the model sees.",
                "Note why a vague docstring creates a prompt bug, not just a code-style issue.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Read `openai_basics.py` and the provider bridge",
            minutes=90,
            body=md(
                """
                Read `week_01_foundations/openai_basics.py` from top to bottom, then open
                `tutorial_kit/providers.py` and `tutorial_kit/env.py` alongside it. Follow three paths:

                1. `build_basic_agent` and `build_structured_agent`: compare the instructions, tools, and
                   `output_type` differences.
                2. `offline_demo`: trace how the scripted model supplies tool calls and an assistant message,
                   while the *real* Runner validates arguments, executes tools, appends tool outputs, and
                   validates the Pydantic output.
                3. `openai_live_model`: see how OpenRouter becomes a Chat Completions model with the configured
                   base URL and key, and why tracing is disabled in that route.

                Do not print `.env` values while inspecting environment loading. Read the names and precedence
                rules; keys stay in memory.
                """
            ),
            tasks=(
                "Annotate the exact `ScriptedModel` steps in `offline_demo()`.",
                "Explain why the offline test still exercises `@function_tool` validation.",
                "Trace how `OPENROUTER_API_KEY` changes the live model path without changing agent code.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Strengthen the tool and typed contract",
            minutes=120,
            body=md(
                """
                Return to your `recent_deploys` tool. Tighten it like production code: use a typed argument,
                handle unknown services deterministically, and make the docstring state what is returned. Then
                add a constrained field to `IncidentSummary` (for example an `incident_id` pattern) and confirm
                the generated schema reflects it.

                Extend the offline script so the new tool is called during a real `Runner.run()` pass. Add
                assertions for the tool result and the typed `final_output`; use `model.assert_complete()` so a
                future refactor that drops a model call fails loudly. Finally inspect the result object in a
                short script: `new_items`, `last_agent`, `to_input_list()`, and
                `context_wrapper.usage.requests`. Explain which field you would persist and which one is only
                diagnostic.
                """
            ),
            tasks=(
                "Harden the tool docstring, error handling, and type hints.",
                "Add a `Field(pattern=r'^INC-\\d+$')`-style constraint to a typed summary field and inspect its schema.",
                "Print `new_items`, `last_agent`, `to_input_list()`, and usage from one offline result.",
                "Run the Week 1 OpenAI tests after each meaningful change.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Compare offline proof with a live call",
            minutes=60,
            body=md(
                """
                Run the Week 1 offline lab again and then run the live path if your configured route is
                available: `uv run python -m week_01_foundations.lab --live`. Do not paste credentials into
                commands or logs. If no live route is configured, stay offline and explain exactly which claims
                remain untested.

                Compare what the live model chose (tool, arguments, wording) with what your deterministic script
                assumed. Live behavior is model judgment; your script tests the application-owned contract.
                Write down one difference and one thing you would add to an evaluation set before trusting the
                agent in production.
                """
            ),
            tasks=(
                "Run `uv run python -m week_01_foundations.lab --offline` and note the OpenAI section.",
                "If credentials are available, run `--live` and compare tool choice and typed output.",
                "Record one live failure mode that deterministic tests cannot catch.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Result-surface map and exit ticket",
            minutes=60,
            body=md(
                """
                Create a small table with four rows: final answer, next-turn history, structured output, and
                usage. For each, write the OpenAI field or method and when you would use it. Include
                `final_output`, `to_input_list()`, `output_type` + `final_output`, and
                `context_wrapper.usage`.

                Then answer the exit ticket in two sentences: why can a tool error produce a string where a
                Pydantic model was expected, and why should an output guardrail check the type before reading
                fields? Bring that question to Day 3 when you compare Claude's message stream.
                """
            ),
            tasks=(
                "Complete the four-row result-surface table.",
                "Write two sentences on typed outputs and tool-error edge cases.",
                "Read the Day 3 Claude quickstart before stopping.",
            ),
        ),
    ),
    lab="uv run python -m week_01_foundations.lab --offline",
    checkpoint=(
        "What is the difference between an `Agent` and `Runner`?",
        "Which OpenAI result surface gives a replayable input list for the next turn?",
        "Why does this course explicitly choose a model and provider adapter in production code?",
    ),
    deliverable="Hardened OpenAI tool plus a typed-output test and a completed result-surface map.",
    sources=(
        SOURCES["openai_agents"],
        SOURCES["openai_models"],
        SOURCES["openai_tools"],
        SOURCES["openai_results"],
        SOURCES["openai_running"],
        SOURCES["openai_testing"],
    ),
)

DAY_3 = StudyDay(
    day=3,
    title="Claude SDK in depth",
    focus="CLI sessions, ClaudeAgentOptions, in-process MCP tools, and structured output.",
    outcomes=(
        "Explain the Claude Agent SDK subprocess model and the message types it yields.",
        "Build and register an in-process MCP tool with `@tool` and `create_sdk_mcp_server()`.",
        "Request and validate structured output from `ResultMessage.structured_output`.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Two runtimes, one comparison grid",
            minutes=60,
            body=md(
                """
                On one page, fill a grid with OpenAI versus Claude for: where the loop runs, who executes
                built-in/file tools, how custom Python tools are registered, how state is stored, and how a final
                result is represented. Mark anything you cannot yet defend with a question mark.

                Then read the [Claude Agent SDK Python reference](https://code.claude.com/docs/en/agent-sdk/python)
                section that compares `query()` and `ClaudeSDKClient`. Add one row for "multi-turn control" to
                your grid. The goal is to know which runtime feature you would reach for before writing code.
                """
            ),
            tasks=(
                "Fill the six-row runtime comparison grid from memory.",
                "Add a row for `query()` vs `ClaudeSDKClient`.",
                "List which rows need to be verified against official docs.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="The CLI-backed agent loop and option surface",
            minutes=90,
            body=md(
                """
                Read [How the agent loop works](https://code.claude.com/docs/en/agent-sdk/agent-loop),
                [Work with sessions](https://code.claude.com/docs/en/agent-sdk/sessions) up to the session
                concepts section, and the options table in the
                [Python reference](https://code.claude.com/docs/en/agent-sdk/python).

                The SDK yields `SystemMessage` initialization metadata, `AssistantMessage` content blocks
                (text, tool calls, thinking), and a final `ResultMessage` carrying subtype, result, usage,
                estimated cost, session ID, and optional structured output. When partial streaming is enabled,
                `StreamEvent` delivers raw API deltas.

                `ClaudeAgentOptions` is the session's configuration: system prompt, model, tools, MCP servers,
                permissions, hooks, agents, `cwd`, `setting_sources`, `output_format`, `max_turns`, and budget.
                `setting_sources=[]` prevents loading ambient user/project/local Claude Code settings such as
                `CLAUDE.md` and hooks; that is a deliberate isolation choice for the tutorial, not a complete
                multi-tenant boundary.

                Custom tools are async handlers decorated with `@tool`, wrapped by
                `create_sdk_mcp_server(...)`, and named `mcp__<server>__<tool>`. The handler receives one
                `args` dict and returns MCP-style content blocks plus optional structured content.
                """
            ),
            tasks=(
                "List the message classes you expect from a normal query and what each tells you.",
                "Explain why a custom tool is an MCP server even when it runs in your process.",
                "Write down what `setting_sources=[]` does and does not isolate.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Read `claude_basics.py` and the message printer",
            minutes=90,
            body=md(
                """
                Read `week_01_foundations/claude_basics.py` line by line, then `tutorial_kit/claude_io.py` and
                the Claude branch of `tutorial_kit/providers.py`.

                Follow one tool call end to end: `@tool` declaration → `ops_server = create_sdk_mcp_server(...)`
                → options `mcp_servers={"ops": ops_server}` → pre-approved names in `allowed_tools` →
                `offline_demo()` invokes the handler directly with `{"service": ...}` and inspects its content
                blocks. Then read `build_options()` and identify every option that constrains the session.

                Notice the provider bridge: when OpenRouter is configured, Claude Code receives environment
                overrides such as an auth token and base URL. Those values are passed to the subprocess, never
                printed by the tutorial. Explain why the native model override is ignored in that mode.
                """
            ),
            tasks=(
                "Trace one in-process tool from decorator to handler result.",
                "List every option in `build_options()` and the risk it reduces.",
                "Explain how the provider bridge changes the subprocess environment without changing agent code.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Add the third tool on the Claude side",
            minutes=120,
            body=md(
                """
                Implement `mcp__ops__recent_deploys` in `claude_basics.py` using the same shared
                `service_data.recent_deploys` function as the OpenAI agent. Follow the naming convention
                exactly: server key `ops`, tool name `recent_deploys`, public name `mcp__ops__recent_deploys`.
                Add it to `allowed_tools` so it is pre-approved for this read-only operation, and verify the
                in-process server exposes it in `offline_demo()`.

                Add an offline test that calls the handler with a known service and asserts the content text,
                plus one for an unknown service. Then make a small structured-output check: confirm
                `build_options(with_output_schema=True).output_format` contains the Pydantic-generated JSON
                Schema and that `IncidentSummary.model_validate` accepts the shape you expect. Explain why the
                application still validates `ResultMessage.structured_output` itself.
                """
            ),
            tasks=(
                "Add the Claude `recent_deploys` tool and pre-approve its MCP name.",
                "Add deterministic handler tests for known and unknown services.",
                "Verify the `output_format` schema and validate a sample payload with Pydantic.",
                "Run `uv run pytest week_01_foundations/tests`.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Offline proof, live behavior, and workspace hygiene",
            minutes=60,
            body=md(
                """
                Run `uv run python -m week_01_foundations.lab --offline` and inspect the Claude section. Then,
                if your configured route has credentials, run `--live` and watch for `SystemMessage`,
                `AssistantMessage`, tool calls, and the final `ResultMessage`. Remember that OpenRouter-routed
                DeepSeek can emit harmless Claude Code warnings about unrecognized model names; distinguish
                those from application errors.

                Record the live `session_id`, result subtype, and whether structured output was populated. If
                you run any file-writing demos later, clean generated workspace files; for Week 1 the tools are
                read-only.
                """
            ),
            tasks=(
                "Run the offline lab and record the Claude options output.",
                "If available, run live and capture session behavior without exposing secrets.",
                "Write down one thing the offline Claude path does not exercise.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Claude result map and exit ticket",
            minutes=60,
            body=md(
                """
                Build a table for Claude messages: `SystemMessage`, `AssistantMessage`, `ResultMessage`, and
                partial `StreamEvent`. For each, state when it appears and one production use (logging, UI
                rendering, final validation, or streaming display). Add `output_format` →
                `ResultMessage.structured_output` → Pydantic validation as one row.

                Exit ticket: why is the Claude Agent SDK "Claude Code as a library", and which two deployment
                consequences follow from that? Tomorrow you will add streaming and result surfaces, then build
                a side-by-side comparison memo.
                """
            ),
            tasks=(
                "Complete the Claude message map.",
                "Write two deployment consequences of the subprocess model.",
                "Skim the Day 4 sources on results, streaming, and usage.",
            ),
        ),
    ),
    lab="uv run python -m week_01_foundations.lab --offline",
    checkpoint=(
        "What does `create_sdk_mcp_server()` create, and where does its handler run?",
        "Which Claude message carries `structured_output`, usage, cost, and `session_id`?",
        "What does `setting_sources=[]` do, and why is it not full tenant isolation?",
    ),
    deliverable="Claude `recent_deploys` tool with handler tests, validated schema check, and a Claude message map.",
    sources=(
        SOURCES["claude_loop"],
        SOURCES["claude_python"],
        SOURCES["claude_tools"],
        SOURCES["claude_structured"],
        SOURCES["claude_features"],
    ),
)

DAY_4 = StudyDay(
    day=4,
    title="Results, streaming, and comparison",
    focus="Inspect what each SDK returns, stream progress safely, and separate offline proof from live judgment.",
    outcomes=(
        "Navigate `RunResult` and `RunResultStreaming` safely, including paused runs and cancellation.",
        "Parse Claude messages and explain what `usage`, `model_usage`, and `total_cost_usd` do and do not mean.",
        "State the testing boundary between deterministic scripts and live model evaluations.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Closed-book retrieval",
            minutes=60,
            body=md(
                """
                Write answers without notes: (1) what type is `result.final_output` with an `output_type`?
                (2) what does `result.to_input_list()` give you? (3) what fields appear on
                `ResultMessage`? (4) what does `@tool` return? (5) where does a function tool execute in each
                SDK? Then check only the answers you marked uncertain and mark them for spaced review.
                """
            ),
            tasks=(
                "Answer the five retrieval prompts in writing.",
                "Check official docs for the two you were least sure about.",
                "Add one new question to your notes for tomorrow's review.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Result surfaces, streaming lifecycle, and usage",
            minutes=90,
            body=md(
                """
                Read [Results](https://openai.github.io/openai-agents-python/results/),
                [Streaming](https://openai.github.io/openai-agents-python/streaming/), and
                [Usage](https://openai.github.io/openai-agents-python/usage/). Then read the Claude
                [streaming output](https://code.claude.com/docs/en/agent-sdk/streaming-output) and
                [Python reference](https://code.claude.com/docs/en/agent-sdk/python) sections on messages.

                For OpenAI, know the result surfaces: `final_output`, `new_items`, `last_agent`,
                `to_input_list()`, `last_response_id`, `interruptions`, `checkpoint_reason`, `to_state()`,
                `raw_responses`, and guardrail results. With streaming, keep consuming `stream_events()` until
                the iterator ends: post-processing, session persistence, and approval bookkeeping can finish
                after the last visible token. A `message_output_created` event may be an intermediate message;
                only after the stream settles is `final_output` safe to consume, and a stream can end paused
                with interruptions.

                For Claude, `ResultMessage` is the final result boundary. `usage` covers the main loop and
                excludes subagent tokens; `model_usage` includes subagents; `total_cost_usd` is a client-side
                estimate, not a bill. OpenAI's `context_wrapper.usage` exposes requests and token totals, with
                per-request entries, but streaming errors can leave totals incomplete.
                """
            ),
            tasks=(
                "List five OpenAI result fields and one safe use for each.",
                "Write the rule for when `final_output` is safe to read in streaming mode.",
                "Create a 3-row table for Claude `usage`, `model_usage`, and `total_cost_usd`.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Trace scripts, results, and tests",
            minutes=90,
            body=md(
                """
                Open `week_01_foundations/tests/test_week_01.py` and `week_01_foundations/lab.py`. Trace how
                each offline OpenAI test sets up `ScriptedModel` steps and what it asserts: tool validation,
                argument passing, typed output, and completion. Then trace the Claude tests: they exercise
                handlers, options, schema, and CLI metadata rather than a running model.

                Read `tutorial_kit/claude_io.py` to see how message objects are reduced to human-readable lines,
                and `tutorial_kit/ui.py` to see how `run_quiz` scores responses. Write down what each layer
                owns. This separation is the model for later debugging: transport and parsing first, then
                policy, then model judgment.
                """
            ),
            tasks=(
                "Map each test in `test_week_01.py` to an SDK layer and a failure it would catch.",
                "Trace one `ScriptedModel` script from input to final typed output.",
                "Note every place `claude_io.py` hides raw message detail.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Streaming and usage exercises",
            minutes=120,
            body=md(
                """
                Complete two small exercises. First, in a scratch script (or an added function in
                `openai_basics.py`), call `Runner.run_streamed()` and print text deltas only after confirming
                the event type; iterate until the stream finishes, then assert `result.is_complete` and inspect
                `result.final_output`. Explain why printing a text delta as the final answer is unsafe when a
                handoff or tool call can follow.

                Second, write a pure Python helper that takes a tiny result-like object or captured Claude
                `ResultMessage` fields and produces a normalised usage dictionary: requests/tokens for OpenAI,
                main-loop tokens plus model_usage and the estimate flag for Claude. Add a comment stating that
                the Claude cost is an estimate. Keep both exercises out of committed code unless you also add
                tests and documentation.
                """
            ),
            tasks=(
                "Implement a streamed OpenAI call that waits for completion before using `final_output`.",
                "Record what events arrive before and after tool calls.",
                "Write a normalization helper and flag estimated costs explicitly.",
                "Run `uv run pytest week_01_foundations/tests` after any repo edits.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Offline vs live boundary check",
            minutes=60,
            body=md(
                """
                Run `uv run python -m week_01_foundations.lab --offline` and `uv run pytest` for the week.
                Re-read the [OpenAI testing guide](https://openai.github.io/openai-agents-python/testing/) table
                of recipes and compare it with what this repo actually tests. Then, if credentials are configured,
                run one live path and record one decision the model made that no scripted test could guarantee.

                Write a one-sentence rule for your future self: "Deterministic tests prove ___; live evals
                must prove ___." This sentence becomes part of your Week 1 memo.
                """
            ),
            tasks=(
                "Run offline lab and Week 1 tests.",
                "Compare the repo tests with the official testing recipe table.",
                "Optionally run live and note one model-judgment difference.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Comparison memo draft",
            minutes=60,
            body=md(
                """
                Draft a 300-word memo comparing the two runtimes on four axes: loop ownership, tool authoring,
                typed output, and result/usage observability. Use one concrete repo symbol per claim. End with
                a recommendation for a short-lived internal ops assistant that needs typed output and quick
                Python tool iteration, and name one risk of that choice.

                Tomorrow you finish the Week 1 build, run the quiz, and turn this draft into a field memo.
                """
            ),
            tasks=(
                "Write the 300-word comparison memo draft.",
                "Name one risk of your recommendation and one mitigation.",
                "List anything you still cannot explain for Day 5 review.",
            ),
        ),
    ),
    lab="uv run python -m week_01_foundations.lab --offline",
    checkpoint=(
        "When is `RunResultStreaming.final_output` safe to read?",
        "Why is Claude's `total_cost_usd` not authoritative billing?",
        "What can live evaluations prove that deterministic scripts cannot?",
    ),
    deliverable="A working streaming exercise, a usage normalization helper, and a 300-word comparison memo draft.",
    sources=(
        SOURCES["openai_results"],
        SOURCES["openai_streaming"],
        SOURCES["openai_usage"],
        SOURCES["openai_testing"],
        SOURCES["claude_python"],
        SOURCES["claude_streaming"],
    ),
)

DAY_5 = StudyDay(
    day=5,
    title="Build, verify, teach back",
    focus="Finish both SDKs' extensions, prove the contracts, and consolidate Week 1.",
    outcomes=(
        "Finish and test the third tool in both SDKs and explain the remaining differences in contracts.",
        "Run offline tests and quiz, and (when configured) a safe live comparison.",
        "Produce a concise Week 1 field memo and a clear plan for Week 2.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Retrieval grid and gap list",
            minutes=60,
            body=md(
                """
                Rebuild the full Week 1 comparison grid from memory: runtime/loop, tool declaration, tool
                execution, typed output, result surface, streaming, usage, testing boundary. Mark each cell
                Green (can explain and point to code), Yellow (can name but not defend), or Red (blank). Spend
                the rest of this hour on your Red cells using the official sources listed for this day.
                """
            ),
            tasks=(
                "Complete the 8-row retrieval grid.",
                "Convert every Red cell into a specific question.",
                "Verify two Red cells directly in official docs.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Consolidate the contract and evaluation boundary",
            minutes=90,
            body=md(
                """
                Re-read the `RESEARCH.md` architecture and testing sections for Week 1 concepts. Then read the
                official [OpenAI testing guide](https://openai.github.io/openai-agents-python/testing/) and the
                [Claude quickstart](https://code.claude.com/docs/en/agent-sdk/quickstart) with a specific
                question: which failures are deterministic contracts, and which are model judgment?

                Build a two-column list. Deterministic contracts include tool schema generation, argument
                validation, handoff plumbing, guardrail tripwires, approval pauses, session merge behavior, and
                typed-output validation. Model judgment includes choosing the right tool, writing a faithful
                summary, selecting the best evidence, and deciding whether an action is warranted. This split
                drives every later testing decision in the course.
                """
            ),
            tasks=(
                "Write at least six deterministic contracts and four model-judgment behaviors.",
                "Explain why a passing offline suite cannot certify a production agent.",
                "Note one test you would add before increasing autonomy.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Review the finished Week 1 extensions",
            minutes=90,
            body=md(
                """
                Review your changes in both SDKs as if you were reviewing a teammate's PR. Check that the
                shared service data is the single source of truth, that the OpenAI tool's docstring and types
                are accurate, that the Claude handler follows the MCP content-block shape, and that tests cover
                known and unknown services. Compare your implementation with the repository's existing tests.

                Run `uv run python -m week_01_foundations.lab --offline` and read the compare output. Update
                your comparison grid with any surprises. If you changed repo code, run the full Week 1 test
                file and keep the working tree free of generated artifacts.
                """
            ),
            tasks=(
                "Review your two tool implementations against the shared business data.",
                "Run offline lab and Week 1 tests and record the result.",
                "Update the comparison grid with anything surprising.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Finish the Week 1 exercises",
            minutes=120,
            body=md(
                """
                Complete the remaining Week 1 exercises from the README: add the `recent_deploys` tool to both
                SDKs if you have not already, add a Pydantic field constraint, try the `claude_code` system
                prompt preset with an appended instruction, and keep the streaming experiment from Day 4 as a
                scratch file or a documented function with a test. For the preset experiment, record what
                changed in behavior or in the options object; do not assume the preset is "better" for every
                agent.

                Run `uv run pytest week_01_foundations/tests`, then `uv run python -m week_01_foundations.lab --offline`.
                If a live route is configured, run one safe live check in each SDK and note tool choice,
                structured output, and any provider-specific warnings. Never print `.env` secrets.
                """
            ),
            tasks=(
                "Complete the README exercises or document why one is intentionally skipped.",
                "Run `uv run pytest week_01_foundations/tests` and `uv run python -m week_01_foundations.lab --offline`.",
                "Optionally run the live check and record observed behavior.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Checkpoint quiz and final lab pass",
            minutes=60,
            body=md(
                """
                Run `uv run python -m week_01_foundations.lab --quiz` and answer every question before reading
                explanations. Target 5/5; for any miss, write the correct concept in one sentence and why the
                tempting alternative is wrong. Then run `--offline` one final time from a clean terminal to
                confirm the lab has no hidden dependency on your notes or environment state.
                """
            ),
            tasks=(
                "Score the Week 1 quiz; log every miss and its correction.",
                "Run one final clean offline pass.",
                "Check `git status` and remove any scratch artifacts you did not intend to keep.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Field memo and Week 2 bridge",
            minutes=60,
            body=md(
                """
                Turn your Day 4 draft into a 300–400 word **Week 1 field memo**: the two runtime models, tool
                authoring, typed output, testing boundary, and a recommendation with one named risk. Add a
                "still unverified" line for anything you could only learn from a live model.

                Preview Week 2 by asking: when one agent is not enough, who should own the reply? Read the Week 2
                README learning objectives and skim `week_02_orchestration/openai_orchestration.py`. Stop when
                you can state the difference between a handoff and an agent-as-tool in one sentence.
                """
            ),
            tasks=(
                "Write and store the Week 1 field memo.",
                "Write one sentence distinguishing handoff from agent-as-tool.",
                "List two Week 2 questions to answer tomorrow.",
            ),
        ),
    ),
    lab="uv run python -m week_01_foundations.lab --quiz",
    checkpoint=(
        "Can you explain the two runtimes without notes, naming one concrete symbol from each?",
        "Which Week 1 failure mode requires a live evaluation rather than a ScriptedModel test?",
        "What is the difference between a handoff and an agent-as-tool, in one sentence?",
    ),
    deliverable="Completed extensions in both SDKs, a clean offline test run, quiz score logged, and the Week 1 field memo.",
    sources=(
        SOURCES["openai_guide"],
        SOURCES["openai_testing"],
        SOURCES["claude_overview"],
        SOURCES["claude_quickstart"],
    ),
)

PLAN = WeekLessonPlan(
    week=1,
    summary=(
        "Start with the shared operating model, then build the same Lumen operations assistant in both SDKs. "
        "You finish the week able to explain where each loop runs, how tools and typed outputs are enforced, "
        "what streaming and result surfaces expose, and what deterministic tests can and cannot prove."
    ),
    weekly_project=(
        "Extend the Week 1 Lumen agent with a deterministic `recent_deploys` tool in both SDKs, add a typed "
        "constraint, and write a 300–400 word comparison memo with one named production risk."
    ),
    days=(DAY_1, DAY_2, DAY_3, DAY_4, DAY_5),
)
