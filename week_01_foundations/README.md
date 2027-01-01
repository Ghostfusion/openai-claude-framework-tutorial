# Week 1 — Foundations: Agents, Loops, Tools, and Structured Output

**Estimated time:** 5 study days × 8 hours = **40 hours** in the web UI Lesson tab (the lab itself takes 90–120 minutes) · **Folder:** `week_01_foundations/` · **Lab:** `uv run python -m week_01_foundations.lab`

This week gets one agent running in each SDK, then looks under the hood at the two very different runtimes.

| File | Purpose |
| --- | --- |
| `service_data.py` | Shared fictional Lumen service owners/statuses, so both SDK examples use the same business rules. |
| `openai_basics.py` | OpenAI Agents SDK: `Agent`, `Runner`, `@function_tool`, Pydantic `output_type`, offline `ScriptedModel`. |
| `claude_basics.py` | Claude Agent SDK: `query()`, `ClaudeAgentOptions`, `@tool` + `create_sdk_mcp_server()`, `output_format`. |
| `lab.py` | Interactive menu, offline mode, live mode, comparison, and checkpoint quiz. |
| `tests/test_week_01.py` | Deterministic offline tests for both SDK integrations. |

## Learning objectives

By the end of this week you can:

1. Explain what runs the agent loop in each SDK: your application process (`Runner`) vs the bundled Claude Code CLI subprocess (`query()`).
2. Create a tool in OpenAI with `@function_tool` and in Claude with `@tool` + `create_sdk_mcp_server()`.
3. Return validated structured output using `output_type` (OpenAI) and `output_format` + `ResultMessage.structured_output` (Claude).
4. Point to the exact message/result types to inspect when something goes wrong.
5. Run both SDKs offline against deterministic checks before spending API tokens.

## Run it

```bash
# Offline: no API keys needed (uses ScriptedModel + local checks)
uv run python -m week_01_foundations.lab --offline

# Interactive menu
uv run python -m week_01_foundations.lab

# Live (set OPENAI_API_KEY and/or ANTHROPIC_API_KEY in .env first)
uv run python -m week_01_foundations.lab --live

# Checkpoint quiz
uv run python -m week_01_foundations.lab --quiz

# Tests
uv run pytest week_01_foundations/tests
```

## Two architectures, one mental model

| Question | OpenAI Agents SDK | Claude Agent SDK |
| --- | --- | --- |
| What is the agent? | An `Agent`: instructions, model, tools, guardrails, handoffs, optional `output_type`. | A configured Claude Code session: `ClaudeAgentOptions` (system prompt, tools, permissions, MCP servers, hooks, subagents). |
| Who runs the loop? | `Runner` in your Python process calls the model, executes tools, follows handoffs, and returns a result. | The SDK spawns the bundled native Claude Code CLI; the CLI runs the loop and executes tools; your process consumes messages. |
| Entry point | `Runner.run(agent, input)` / `run_sync` / `run_streamed`. | `query(prompt=..., options=...)` for one-shot; `ClaudeSDKClient` for multi-turn/interrupts. |
| Final result | `RunResult.final_output`; `to_input_list()` gives replayable history. | `ResultMessage` (subtype, result, usage, `total_cost_usd`, `session_id`, `structured_output`). |
| Tool execution | Your Python functions (or hosted OpenAI tools) run in your runtime. | Built-in Claude Code tools (`Read`, `Edit`, `Write`, `Bash`, `Grep`, `Glob`, `WebSearch`, `Agent`, ...) or MCP tools run on the CLI side. |
| Model choice | OpenAI Responses/Chat Completions plus provider adapters; explicit `model=` recommended in production. | Claude models on Anthropic API or supported cloud providers; bundled CLI default unless `model=` is set. |

**Critical implication:** the Agent SDK is not a thin Messages API wrapper. It is Claude Code's harness as a library. Its CLI subprocess owns a shell, working directory, and local session transcripts, which changes how you host, secure, and scale it ([Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview), [Hosting](https://code.claude.com/docs/en/agent-sdk/hosting)).

## First agent in each SDK

**OpenAI** (`openai_basics.py`):

```python
agent = Agent(
    name="Lumen operations helper",
    instructions=INSTRUCTIONS,
    tools=[lookup_service_owner, get_service_status],
)
result = await Runner.run(agent, "Who owns checkout, and what is its current status?")
print(result.final_output)
```

**Claude** (`claude_basics.py`):

```python
options = ClaudeAgentOptions(
    system_prompt=SYSTEM_PROMPT,
    mcp_servers={"ops": ops_server},
    allowed_tools=["mcp__ops__lookup_service_owner", "mcp__ops__get_service_status"],
    setting_sources=[],          # do not load local Claude Code settings/CLAUDE.md
    permission_mode="default",
    max_turns=6,
)
async for message in query(prompt=prompt, options=options):
    ...
```

`setting_sources=[]` matters for tutorials and deployments: by default the SDK loads the same user, project, and local settings as the CLI, including `CLAUDE.md`, skills, hooks, and permission rules ([Claude Code features in the SDK](https://code.claude.com/docs/en/agent-sdk/claude-code-features)).

## Tools: schema from a function vs explicit in-process MCP

| | OpenAI Agents SDK | Claude Agent SDK |
| --- | --- | --- |
| Declaration | `@function_tool` on a typed Python function. Schema and argument validation come from type hints/docstrings/Pydantic. | `@tool("name", "description", schema)` on an async handler taking one `args: dict`. |
| Registration | Pass the decorated function in `Agent(tools=[...])`. | Wrap tools in `create_sdk_mcp_server(name=..., tools=[...])`, then pass `mcp_servers={"ops": server}`. |
| Permission | Tools in `tools=[...]` are callable by the model; side effects are gated with `needs_approval=True` or tool guardrails. | MCP tools are not callable until permitted. `allowed_tools=["mcp__ops__tool_name"]` pre-approves; unlisted calls fall through to permission mode/`can_use_tool`. |
| Handler return | Normal Python value (string, dict, list, ...). | `{"content": [{"type": "text", "text": "..."}], ...}`; optional `structuredContent`, `isError`. |

Claude naming convention: `mcp__<server-key>__<tool-name>`. Dots and spaces in the server key become `_` ([Claude custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools), [MCP](https://code.claude.com/docs/en/agent-sdk/mcp)).

## Structured output

- **OpenAI:** set `output_type=IncidentSummary` on `Agent`. `RunResult.final_output` is validated into that Pydantic type.
- **Claude:** pass `output_format={"type": "json_schema", "schema": IncidentSummary.model_json_schema()}`. Read `ResultMessage.structured_output` and validate it yourself with Pydantic.

OpenAI also exposes `AgentOutputSchema` for non-Pydantic schemas; Claude accepts JSON Schema (draft-07 validation; `format` is annotation-only) and retries on mismatch up to its limit ([OpenAI agents](https://openai.github.io/openai-agents-python/agents/), [Claude structured outputs](https://code.claude.com/docs/en/agent-sdk/structured-outputs)).

## Guided walkthrough

1. Run `--offline`. Observe:
   - OpenAI's `ScriptedModel` supplies a `function_call` then an `assistant_message`; the **real** `Runner` validates arguments, runs `get_service_status`, feeds `function_call_output` back, and validates the typed output. `model.calls == 2`.
   - Claude's `@tool` handler is a plain `SdkMcpTool` whose `.handler({...})` can be called directly. The options object shows the in-process `sdk` MCP server and schema.
2. Open `openai_basics.py` and `claude_basics.py` side by side. Note that the business data lives in `service_data.py`; only the wrappers differ.
3. With keys set, run `--live`. Compare the live output with the offline output. Notice what offline mode can and cannot prove: it proves orchestration/tool plumbing; it cannot prove a live model chooses the right tool or arguments.
4. Run the quiz.

## Exercises

1. **Add a tool.** Add `get_recent_deploys(service: str)` returning a fictional deploy summary to both SDKs. In Claude, add `"mcp__ops__get_recent_deploys"` to `allowed_tools`. Update the offline tests to script a call to it.
2. **Constrain a field.** In OpenAI, add `Field(pattern=r"^INC-\\d+$")` to an `incident_id` field; in Claude, confirm the generated JSON Schema includes `pattern`. (Note: Claude treats `format` as annotation-only; test actual validation behavior with a live call.)
3. **Use the `claude_code` preset.** Change Claude's `system_prompt` to `{"type": "preset", "preset": "claude_code", "append": "You are operating a Lumen ops desk."}`. Compare behavior with the custom prompt. The docs recommend the preset for coding-agent-like surfaces and a custom prompt for non-coding agents.
4. **Stream OpenAI output.** Add a small live function using `Runner.run_streamed(...)` and print `ResponseTextDeltaEvent` deltas, following the official streaming pattern. Explain why the stream's `final_output` is only safe after the stream settles.

## Checkpoint answers

Run `--quiz` for explanations, or check yourself:

| # | Answer | Why |
| --- | --- | --- |
| 1 | B | `Runner` drives the loop; `Agent` is configuration. |
| 2 | B | `query()` spawns/supervises the bundled Claude Code CLI over stdio. |
| 3 | B | Claude custom tools are in-process MCP servers (`@tool` + `create_sdk_mcp_server`). |
| 4 | B | `setting_sources=[]` skips user/project/local settings and `CLAUDE.md` (some host-level inputs still load; see Week 4). |
| 5 | A | OpenAI uses `output_type`; Claude uses `output_format` and `ResultMessage.structured_output`. |

## Sources

- OpenAI Agents SDK intro: <https://openai.github.io/openai-agents-python/>
- OpenAI quickstart: <https://openai.github.io/openai-agents-python/quickstart/>
- OpenAI agents: <https://openai.github.io/openai-agents-python/agents/>
- OpenAI tools: <https://openai.github.io/openai-agents-python/tools/>
- OpenAI testing (`ScriptedModel`): <https://openai.github.io/openai-agents-python/testing/>
- OpenAI Agents guide: <https://developers.openai.com/api/docs/guides/agents/sdk>
- Claude Agent SDK overview: <https://code.claude.com/docs/en/agent-sdk/overview>
- Claude quickstart: <https://code.claude.com/docs/en/agent-sdk/quickstart>
- Claude agent loop: <https://code.claude.com/docs/en/agent-sdk/agent-loop>
- Claude custom tools: <https://code.claude.com/docs/en/agent-sdk/custom-tools>
- Claude structured outputs: <https://code.claude.com/docs/en/agent-sdk/structured-outputs>
- Claude Python reference: <https://code.claude.com/docs/en/agent-sdk/python>
