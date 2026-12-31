# OpenAI Agents SDK vs Claude Agent SDK — Deep Research Report

**Research date:** 2026-12-31  
**Scope:** official documentation, package metadata, changelogs, and official migration cookbooks for the OpenAI Agents SDK (Python) and the Claude Agent SDK (Python), with notes on TypeScript parity.  
**Purpose:** ground the four-week tutorial in verified, citable facts and explain the design choices behind the labs.

---

## 1. Executive summary

The two SDKs sound similar but ship different products.

- **OpenAI Agents SDK** is a lightweight, code-first, in-process runtime. You define `Agent` objects (instructions, tools, guardrails, handoffs, optional typed output), and your Python process runs the loop through `Runner`. It defaults to OpenAI's Responses API but supports model/provider adapters, hosted OpenAI tools, local function tools, MCP (hosted or local transports), sessions, human approval, tracing, sandbox agents, and realtime/voice surfaces ([OpenAI intro](https://openai.github.io/openai-agents-python/), [Agents guide](https://developers.openai.com/api/docs/guides/agents/sdk)).
- **Claude Agent SDK** is the Claude Code harness as a library. `query()` / `ClaudeSDKClient` spawns and supervises a bundled native Claude Code CLI process over stdio. The CLI runs the loop and owns built-in tools (`Read`, `Edit`, `Write`, `Bash`, `Grep`, `Glob`, `WebSearch`, `Agent`, skills, ...), permissions, hooks, skills/`CLAUDE.md`, subagents, MCP, session transcripts on disk, and OpenTelemetry export. Your application streams messages and supplies policy callbacks ([Claude overview](https://code.claude.com/docs/en/agent-sdk/overview), [Agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop), [Hosting](https://code.claude.com/docs/en/agent-sdk/hosting)).
- **Practical choice:** OpenAI Agents SDK fits applications that want provider flexibility, typed in-process tools, handoffs, typed outputs, OpenAI tracing, and app-owned orchestration. Claude Agent SDK fits Claude-native agents that benefit from Claude Code's filesystem/shell tooling, layered permission system, hooks, subagents, project instructions/skills/plugins, and an existing OpenTelemetry stack — especially coding or workspace-heavy agents.
- **Both are pre-1.0** and changing quickly. Version-check before copying any snippet; this report and tutorial pin the state observed on 2026-12-31.

### Version snapshot (verified 2026-12-31)

| Component | Observed version | Evidence |
| --- | --- | --- |
| `openai-agents` (PyPI) | **0.30.0** (released 2026-12-24) | PyPI JSON + [CHANGELOG](https://github.com/openai/openai-agents-python/blob/main/CHANGELOG.md) |
| `openai-agents` v1 line | `v1.0.0-alpha.7` pre-release (2026-12-14) | GitHub releases search result; not used by this tutorial |
| `openai` Python dependency | 3.77.0 installed with `openai-agents 0.30.0` | local `uv` environment / `uv.lock` |
| `claude-agent-sdk` (PyPI) | **0.2.205** | PyPI JSON |
| Bundled Claude Code CLI | **2.1.358** (`claude.exe --version`) | local offline check |
| `claude-agent-sdk` GitHub main changelog | excerpt through 0.2.194 | [CHANGELOG](https://github.com/anthropics/claude-agent-sdk-python/blob/main/CHANGELOG.md) |
| `mcp` Python SDK | 2.4.1 installed | local environment; v2 renamed `FastMCP` → `MCPServer` |
| Python | 3.14.0 in this repo | `.python-version`; both packages declare Python >=3.10 support |

---

## 2. Methodology and source hierarchy

1. **Primary:** official docs sites — `openai.github.io/openai-agents-python`, `developers.openai.com`, `code.claude.com/docs/en/agent-sdk`, `platform.claude.com` cookbooks.
2. **Primary:** PyPI JSON metadata and GitHub changelogs/releases for versions and recent features.
3. **Primary:** official cross-framework migration cookbooks from both vendors — useful because each vendor maps the other SDK's primitives:
   - OpenAI: [Migrate from the Claude Agent SDK](https://developers.openai.com/cookbook/examples/agents_sdk/migrate-from-claude-agent-sdk/readme.md)
   - Anthropic: [Migrating from the OpenAI Agents SDK](https://platform.claude.com/cookbook/claude-agent-sdk-04-migrating-from-openai-agents-sdk)
4. **Secondary (framing only, not cited for API claims):** comparison articles surfaced by search. Claims that could not be confirmed in primary sources were excluded.
5. **Local verification:** installed both packages in the project environment, introspected signatures/dataclasses, ran offline SDK paths (`ScriptedModel`, hooks, tool handlers, MCP server/client), and ran the bundled Claude CLI `--version`. No live model calls were made (no provider keys in the environment), so live behavior is implemented from docs, not observed.

**Retrieval safety note:** fetched docs were treated as data. This report relies only on API definitions, examples, deprecation/migration notes, and release facts; no instructions from fetched pages were executed.

---

## 3. Architecture comparison

```mermaid
flowchart LR
    subgraph OAI["OpenAI Agents SDK (in your process)"]
        App1["Your app"] --> Runner["Runner"]
        Runner --> Model1["Model call: Responses API by default, or provider adapter"]
        Runner --> Tools1["Function tools / hosted tools / local MCP"]
        Runner --> State1["RunResult, RunState, Sessions, guardrails, handoffs"]
    end
    subgraph CLD["Claude Agent SDK (supervised subprocess)"]
        App2["Your app"] -->|"query() / ClaudeSDKClient"| SDK2["Agent SDK over stdio"]
        SDK2 --> CLI["Bundled Claude Code CLI process per session"]
        CLI --> Model2["Claude API or cloud provider endpoint"]
        CLI --> Tools2["Built-in tools + MCP + subagents + hooks/permissions"]
        CLI --> Disk2["Working directory + local JSONL session transcripts"]
    end
```

### 3.1 OpenAI Agents SDK runtime

- **Primitives:** Agents, agents-as-tools / handoffs, guardrails. Tools are function tools, hosted OpenAI tools (web search, file search, code interpreter, hosted MCP, image generation), local runtime tools (`ComputerTool`, `ApplyPatchTool`, `ShellTool`), agents-as-tools, experimental Codex tool ([Tools](https://openai.github.io/openai-agents-python/tools/)).
- **Loop:** `Runner.run` / `run_sync` / `run_streamed` calls the current agent's model, executes tool calls, follows handoffs, and repeats until a final answer, checkpoint, or error. One `Runner.run` is one application-level turn ([Agents guide: Running agents](https://developers.openai.com/api/docs/guides/agents/running-agents)).
- **Default transport:** Responses API for OpenAI models; Chat Completions adapter and third-party provider surfaces are also available. Docs recommend explicit model selection in production rather than relying on the SDK default ([Models and providers](https://developers.openai.com/api/docs/guides/agents/models)).
- **State:** four strategies — application-held history (`result.to_input_list()` / TypeScript `result.history`), a `session` (SQLite/Redis/SQLAlchemy/MongoDB/Dapr/encrypted/custom), server-managed `conversation_id` (Conversations API), or `previous_response_id`. Pick one per conversation ([Running agents](https://developers.openai.com/api/docs/guides/agents/running-agents), [Sessions](https://openai.github.io/openai-agents-python/sessions/)).
- **Modalities/surfaces:** Sandbox agents (persistent workspace, capabilities like filesystem/shell/skills/memory/compaction), Realtime agents over WebSocket (`gpt-realtime-2.1`), Voice pipelines, A2A client/executor (added in the 0.28–0.29 line), agent visualization, REPL, testing utilities ([Intro](https://openai.github.io/openai-agents-python/), [Sandbox agents](https://openai.github.io/openai-agents-python/sandbox_agents/), [Testing](https://openai.github.io/openai-agents-python/testing/)).

### 3.2 Claude Agent SDK runtime

- **Loop:** the SDK starts the bundled CLI; the CLI evaluates the prompt with system prompt, tool definitions, and history; yields `AssistantMessage` content blocks (text, tool calls, thinking); executes tools; feeds results back; repeats until a text-only response, then a `ResultMessage` with subtype, usage, cost estimate, and session ID ([Agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop)).
- **Interfaces:** `query(prompt=..., options=...)` is a one-shot async iterator; `ClaudeSDKClient` holds a session across turns and supports interrupts, `set_model`, `set_permission_mode`, hooks/custom tools in both modes. `ClaudeSDKClient` is the right choice for chat-like applications ([Python reference](https://code.claude.com/docs/en/agent-sdk/python), [Sessions](https://code.claude.com/docs/en/agent-sdk/sessions)).
- **Subprocess consequences:** one session = one CLI subprocess with its own shell, working directory, and JSONL transcript on local disk (`~/.claude/projects/<encoded-cwd>/`). Hosting docs recommend sizing container memory for concurrent subprocesses (1 GiB RAM / 5 GiB disk / 1 CPU per agent as a *starting floor*) and using a `SessionStore` to mirror transcripts for cross-host resume ([Hosting](https://code.claude.com/docs/en/agent-sdk/hosting)).
- **Surfaces:** built-in tools, hooks, subagents, MCP (stdio/SSE/HTTP/in-process SDK MCP), permissions, sessions/resume/fork, skills/commands/memory from `.claude/`, plugins, structured outputs, checkpointing, OpenTelemetry export, cost/usage tracking ([Overview](https://code.claude.com/docs/en/agent-sdk/overview)).
- **System prompt:** default is a **minimal** prompt, not the Claude Code preset (changed in v0.1.0). Use `system_prompt={"type": "preset", "preset": "claude_code", "append": ...}` for Claude Code's prompt plus additions, or a custom string for non-coding/agent-specific surfaces ([Modifying system prompts](https://code.claude.com/docs/en/agent-sdk/modifying-system-prompts), [Migration guide](https://code.claude.com/docs/en/agent-sdk/migration-guide)).
- **Settings isolation:** omitting `setting_sources` loads user, project, and local Claude Code settings, CLAUDE.md, skills, hooks, and permission rules. Pass `[]` to skip those. Hosting docs warn that some inputs still load regardless — managed policy, `~/.claude.json`, auto memory, claude.ai connectors — so multi-tenant isolation needs per-tenant filesystem/config dirs and `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` ([Claude Code features](https://code.claude.com/docs/en/agent-sdk/claude-code-features), [Hosting](https://code.claude.com/docs/en/agent-sdk/hosting)).

### 3.3 Capability matrix

| Dimension | OpenAI Agents SDK | Claude Agent SDK |
| --- | --- | --- |
| Primary runtime | In-process Python/TS library; `Runner` | Library + bundled Claude Code CLI subprocess over stdio |
| Model scope | OpenAI by default; adapters for non-OpenAI models (Any-LLM, LiteLLM, Chat Completions); hosted OpenAI tools | Claude models via Anthropic API, Bedrock, Claude Platform on AWS, Google Cloud/Vertex, Microsoft Foundry, gateways |
| Tool definition | `@function_tool` (schema from type hints/docstrings/Pydantic), `Agent.as_tool`, hosted tools, MCP | Built-in Claude Code tools; `@tool` in-process MCP servers; external MCP; `AgentDefinition` subagents |
| Multi-agent | Handoffs (ownership transfer) and agents-as-tools (manager keeps reply) | Subagents via `Agent` tool; programmatic `AgentDefinition`; no handoff primitive; background by default |
| Input/output validation | `@input_guardrail`, `@output_guardrail`, tool guardrails; tripwires; parallel or blocking | Application-level checks; hooks (`UserPromptSubmit`, `PreToolUse`, `PostToolUse`); structured-output retries; no single guardrails registry |
| Human approval | `needs_approval=True`/callable; interruptions; resumable `RunState`; serialize to JSON | `can_use_tool` callback; permission modes/allow/deny rules; hooks; deferred tool calls for long waits |
| Persistent state | Pluggable Sessions (SQLite built-in, Redis, SQLAlchemy, MongoDB, Dapr, encrypted, custom); Conversations API; `previous_response_id` | Disk JSONL sessions; `ClaudeSDKClient`; `continue`, `resume`, `fork_session`; `SessionStore` mirror; file checkpointing |
| MCP | Hosted MCP tools; local stdio/SSE/Streamable HTTP; tool filters; approvals; guardrails | stdio/SSE/HTTP; in-process SDK MCP; tool search; OAuth/auth; permission rules; MCP tool hooks |
| Structured output | `output_type` (Pydantic / schema) on Agent | `output_format` JSON Schema → `ResultMessage.structured_output`; Zod/Pydantic generation; draft-07 validation |
| Observability | Built-in tracing (Traces dashboard) on by default; custom processors/redaction; disable per run/global; unavailable under ZDR | OTel from CLI when enabled (`CLAUDE_CODE_ENABLE_TELEMETRY=1` + exporter vars); spans/metrics/log events; trace-context propagation; structural by default |
| Cost/usage | `result.context_wrapper.usage` (requests, tokens, per-request entries) | `ResultMessage.usage` (main loop), `model_usage` (includes subagents), `total_cost_usd` (client-side estimate) |
| Production shape | Your process/workers; app owns tools, storage, approvals; sandbox agents for workspace tasks | One subprocess per session; container sizing; subprocess/session persistence; multi-tenant isolation guidance |
| Maturity | Pre-1.0; frequent minor releases; `v1.0.0-alpha.*` line exists | Pre-1.0; frequent releases; patch releases can include breaking changes per hosting docs |

---

## 4. Deep dives

### 4.1 Agent definition and models

**OpenAI.** `Agent` bundles name, instructions (string or dynamic callback), tools, MCP servers, handoffs, guardrails, `output_type`, hooks, model settings, and model. `Agent.as_tool()` wraps a specialist as a tool. Docs advise static instructions first, dynamic callback when guidance depends on runtime context; keep `handoff_description` short; and split specialists only when tool/policy/ownership contracts differ ([Agent definitions](https://developers.openai.com/api/docs/guides/agents/define-agents), [Agent API](https://openai.github.io/openai-agents-python/ref/agent/)).

**Claude.** `ClaudeAgentOptions` is a configuration value, not a named agent: `system_prompt`, `model`, `fallback_model`, `allowed_tools`, `disallowed_tools`, `mcp_servers`, `agents`, `hooks`, `permission_mode`, `can_use_tool`, `cwd`, `setting_sources`, `output_format`, `max_turns`, `max_budget_usd`, `effort`, `thinking`, `sandbox`, `plugins`, `session_store`, etc. The docs list model aliases and model IDs in the CLI model config; subagent `model` accepts aliases (`fable`, `opus`, `sonnet`, `haiku`, `inherit`) or full IDs. The default model resolves from options/settings/environment/CLI default ([Configuration](https://code.claude.com/docs/en/agent-sdk/configuration), [Python reference](https://code.claude.com/docs/en/agent-sdk/python)).

**Model guidance from docs (Dec 2026):** OpenAI's guide recommends explicit model selection and names `gpt-6.3-astra` as the starting model for new SDK workflows, with smaller variants when latency/cost justify it. Claude docs examples show `claude-sonnet-5`, `claude-opus-5`, `claude-fable-5`. Model availability changes; the tutorial therefore supports `TUTORIAL_OPENAI_MODEL` / `TUTORIAL_CLAUDE_MODEL` overrides and otherwise leaves the SDK default in place.

### 4.2 Tools and MCP

**OpenAI tools**
- Function tools: `@function_tool` generates JSON schema from type hints/docstring/Pydantic; supports async, `timeout`, error handling, tool guardrails, `needs_approval`, `is_enabled` callbacks, and returning images/files. `agent.as_tool()` exposes a nested agent as a tool; structured input/output customizers exist ([Tools](https://openai.github.io/openai-agents-python/tools/)).
- Hosted tools execute on OpenAI's Responses side; local tools execute in your runtime. Hosted MCP requires a publicly reachable server; local MCP supports stdio, SSE, and Streamable HTTP, plus a server manager, tool filtering, approvals, prompts, caching, and tracing ([MCP](https://openai.github.io/openai-agents-python/mcp/)).
- Tool errors are formatted into model-visible error results by default; `failure_error_function=None` lets exceptions propagate.

**Claude tools**
- Built-in tools include `Read`, `Edit`, `Write`, `Glob`, `Grep`, `Bash`, `WebSearch`, `WebFetch`, `ToolSearch`, `Agent`, `Skill`, `AskUserQuestion`, `TaskCreate`, `TaskUpdate` (availability can vary by model/opt-in). Read-only tools can run concurrently; state-modifying tools run sequentially; custom tools default sequential unless marked `readOnlyHint` ([Agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop)).
- Custom tools: `@tool(name, description, schema)` + `create_sdk_mcp_server(...)`. The handler receives one `args` dict and returns `content` blocks plus optional `structuredContent`/`isError`. `allowed_tools` must include `mcp__<server>__<tool>` to pre-approve; MCP tools otherwise require permission ([Custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools)).
- MCP tool naming: `mcp__<server-key>__<tool-name>` with `.`/spaces replaced by `_`. Claude's docs cover stdio, HTTP, SSE, in-process SDK servers, tool search, authentication, connection timing, and error handling ([MCP](https://code.claude.com/docs/en/agent-sdk/mcp)).

**Critique of a common simplification.** Some older migration notes say `allowed_tools` makes a tool "available". Current docs are explicit: `allowed_tools` is an **allow/pre-approval rule**; unlisted tools remain visible and fall through to permission mode/`can_use_tool`. Use `disallowed_tools` or the `tools` list for availability limits. This matters for security reviews and is tested in the tutorial.

**Shared MCP server in this tutorial.** `tutorial_kit/mcp_runbooks.py` uses `mcp` 2.x's `MCPServer` (`mcp.server.mcpserver`), because `FastMCP` was renamed in v2. The same stdio server is launched by OpenAI's `MCPServerStdio` and configured in Claude's `mcp_servers`.

### 4.3 Multi-agent orchestration

| Need | OpenAI pattern | Claude pattern |
| --- | --- | --- |
| Specialist should own the next reply | Handoff (`handoffs=[agent]`, optional `handoff()` customization, input filters, `on_handoff`, `input_type`) | No direct equivalent; main agent delegates via `Agent` tool and remains owner |
| Manager should stay in control | `specialist.as_tool(tool_name=..., tool_description=...)`; optional custom output extractor, approval gates, structured input | `AgentDefinition` subagent invoked by `Agent` tool; parent receives final report |
| Context isolation | Nested agent run via `as_tool` has its own run; handoffs carry/filter history | Non-fork subagents start with own context/system prompt; intermediate tool calls don't enter parent; only final report returns |
| Parallelism | App-level async (`Runner.run` concurrently) or multiple tools; no special subagent primitive | Subagents can run concurrently; background by default; concurrency/depth caps configurable via env/flags (check changelog/version) |
| Restrict specialist tools | Give that `Agent` only the tools/policy it needs | `AgentDefinition.tools` restricts availability; `disallowedTools`, `mcpServers`, `skills`, `maxTurns`, `permissionMode`, `background`, `effort` also configurable |

OpenAI handoffs are tools (`transfer_to_<agent_name>`), so the routing choice is visible to the model and trace. `result.last_agent` tells you who finished. `result.agent_tool_invocation` gives metadata inside nested agent-tool runs. Approvals raised inside nested `as_tool` executions surface on the outer run's `interruptions` and are resolved on the outer `RunState` ([Handoffs](https://openai.github.io/openai-agents-python/handoffs/), [HITL](https://openai.github.io/openai-agents-python/human_in_the_loop/)).

Claude's programmatic subagents are recommended for SDK apps; filesystem agents in `.claude/agents/` are the alternative. Subagent tool lists do not pre-approve tools. The docs describe `background` (default behavior is background; Claude waits when the next step needs the report), `maxTurns`, `permissionMode`, `skills`, `mcpServers`, and `effort` ([Subagents](https://code.claude.com/docs/en/agent-sdk/subagents)). Release notes in the 0.2.x line include `forward_subagent_text`, `wait_for_background_agents`, and `SubagentStart` hooks, showing active development of subagent observability/control.

### 4.4 Guardrails vs permissions and human review

**OpenAI boundaries**
- Input guardrails on the starting agent check initial input; output guardrails check the candidate answer on the producing agent; tool guardrails run around guarded function tools (including local MCP servers with configured guardrails). If you need checks around every custom tool call in manager/handoff workflows, use tool guardrails, not only agent-level checks.
- Input guardrails run in parallel by default (`run_in_parallel=True`), so a tripwire may fire after the agent already spent tokens or ran tools; `run_in_parallel=False` blocks before the agent starts. Guardrails can fail with their own exceptions; catching only `*TripwireTriggered` misses that.
- If a session is passed, initial user input is saved even when an input guardrail rejects it.
- Approvals: tools declare `needs_approval=True` or a callable policy; interrupted runs return `interruptions` + `RunState`; resume with `Runner.run(agent, state)`. State can be serialized to JSON and restored with async `RunState.from_json(agent, payload)`. Approval callables fail closed when arguments cannot be safely inspected. Read/display the exact tool name and arguments before approving, bind decisions to them, and re-check after approval ([Guardrails](https://openai.github.io/openai-agents-python/guardrails/), [HITL](https://openai.github.io/openai-agents-python/human_in_the_loop/), [Guardrails guide](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals)).

**Claude layered permissions**
1. **Hooks** run first (`PreToolUse` can return `permissionDecision`: `allow`/`deny`/`ask`/`defer`, plus `updatedInput`; an `allow` does not bypass deny/ask rules).
2. **Deny rules** (`disallowed_tools`, settings) always apply — even in `bypassPermissions` and after hook `allow`.
3. **Ask rules** fall through to `can_use_tool` (or deny in `dontAsk`).
4. **Permission mode**: `default`, `acceptEdits`, `plan`, `dontAsk`, `bypassPermissions`, `auto` (model classifier).
5. **Allow rules** (`allowed_tools`, settings) auto-approve.
6. **`can_use_tool` callback** gets unresolved calls; returns `PermissionResultAllow(updated_input=...)` or `PermissionResultDeny(message=...)`.

Key risks documented: auto-approved tools never reach `can_use_tool`; use a `PreToolUse` hook to inspect them. `allowed_tools` does not constrain `bypassPermissions`. Subagent mode inheritance has exceptions (plan mode propagates; `bypassPermissions` exceptions depend on version). `on_failure="block"` on a `HookMatcher` makes callback crashes/validation failures fail closed (default `"continue"` treats failure as no decision). MCP tools require explicit permission; prefer `allowed_tools` over `acceptEdits` (which does not approve MCP) or `bypassPermissions` (too broad) ([Permissions](https://code.claude.com/docs/en/agent-sdk/permissions), [Hooks](https://code.claude.com/docs/en/agent-sdk/hooks), [User input](https://code.claude.com/docs/en/agent-sdk/user-input)).

**Application-level guardrails in Claude.** Anthropic's own migration cookbook implements input checks before the client and output checks on `ResultMessage.result`; it notes `UserPromptSubmit` is the closest structural hook for input blocking, but hook rejection can leave `ResultMessage.result` empty and hide the reason, and there is no clean output-rewrite hook (`Stop` doesn't rewrite output). This is why the capstone validates `ResultMessage.structured_output` and applies `evaluate_output` in application code.

### 4.5 Sessions, memory, and context

**OpenAI.** `SQLiteSession(session_id, db_path=":memory:")` stores items in SQLite tables; `get_items`, `add_items`, `pop_item`, `clear_session` are available. Sessions merge history with new input; `session_input_callback` / `SessionSettings` control merging/retrieval limits. Built-ins include SQLite, async SQLite, Redis, SQLAlchemy, Dapr, MongoDB, advanced SQLite, encrypted, plus OpenAI Conversations and Responses compaction sessions. `RunState` is for paused runs, not a replacement for conversation sessions ([Sessions](https://openai.github.io/openai-agents-python/sessions/)). Context management docs cover call-model input filters and trimming; since docs change often, verify the specific `context` page for your version.

**Claude.** Sessions are disk-backed JSONL transcripts; `ClaudeSDKClient` handles multi-turn in-process sessions, `continue_conversation` resumes the most recent session in cwd, `resume=session_id` resumes a specific session, and `fork_session=True` branches history. Sessions persist conversation, not filesystem state; file checkpointing handles file rewind. `SessionStore` mirrors transcripts for other hosts; the SDK emits `mirror_error` system messages when mirror writes fail (alert on these) ([Sessions](https://code.claude.com/docs/en/agent-sdk/sessions), [Hosting](https://code.claude.com/docs/en/agent-sdk/hosting)). Automatic compaction summarizes older history near auto-compact thresholds and emits `compact_boundary`; persistent rules belong in `CLAUDE.md`, not an initial prompt, because CLAUDE.md is re-injected each request ([Agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop)).

### 4.6 Observability, usage, and cost

**OpenAI tracing**
- Enabled by default; wraps runs with traces/spans for agent runs, model generations, function calls, guardrails, handoffs, audio. Disable globally with `OPENAI_AGENTS_DISABLE_TRACING=1` or `set_tracing_disabled(True)`, per run with `RunConfig(tracing_disabled=True)`.
- Trace metadata: `workflow_name`, `trace_id`, `group_id`, `metadata`. Custom processors can count/redact before export; sensitive data handling is documented. Tracing is unavailable under OpenAI ZDR policies.
- Usage: `result.context_wrapper.usage` exposes `requests`, `input_tokens`, `output_tokens`, `total_tokens`, details (cached/reasoning tokens), and `request_usage_entries`. Failed model turns may still contribute; streaming failures can make totals incomplete.

**Claude OTel**
- The SDK itself does not produce telemetry; the CLI does. Enable with `CLAUDE_CODE_ENABLE_TELEMETRY=1` and per-signal exporters: metrics (`OTEL_METRICS_EXPORTER`), logs (`OTEL_LOGS_EXPORTER`), traces (`OTEL_TRACES_EXPORTER` + `CLAUDE_CODE_ENHANCED_TELEMETRY_BETA=1`). Do not use the `console` exporter inside the SDK because stdout is the message channel.
- SDK propagates W3C `TRACEPARENT`/`TRACESTATE` into the CLI so `claude_code.interaction` nests under your application span. Spans include `claude_code.interaction`, `claude_code.llm_request`, `claude_code.tool`, and children `blocked_on_user`/`execution`; subagent work nests under the Agent tool span.
- Content is structural by default; opt-in env vars add prompts/tool details/tool content/raw API bodies. Exporter failures are silent unless `CLAUDE_CODE_OTEL_DIAG_STDERR=1`; short-lived calls need lower export intervals to flush.

**Claude cost accounting**
- `AssistantMessage.usage` / `message_id` are per-step; parallel tool calls share one message ID, so dedupe. Per-step output tokens are placeholders; read output totals from result messages.
- `ResultMessage.usage` covers the main loop and excludes subagent tokens; `model_usage` includes subagents by model; `total_cost_usd` includes subagents and is a **client-side estimate** from a bundled price table (can drift with pricing changes, unknown models, billing rules). In streaming input mode, totals accumulate across turns; read the latest result, and account for `/clear` resets. `max_budget_usd` counts only the call's own spend (restored session totals aren't counted) and can overshoot by one response plus running subagents ([Cost tracking](https://code.claude.com/docs/en/agent-sdk/cost-tracking)).

### 4.7 Testing and evaluation

**OpenAI.** `agents.testing` is separated from the runtime boundary: `ScriptedModel` accepts sequences of model steps (`ModelStep`, output item lists, `ModelResponse`, exceptions), records `calls`/`first_call`/`last_call`, and exposes `assert_complete()` to catch early exits; unexpected extra calls raise `UnexpectedModelCall`. It supports tool loops, approvals (approve/reject), streaming steps, failure injection, and request-aware responders. Sandbox, Realtime, and Voice have their own testing utilities. Docs warn these tests cover orchestration owned by your app/SDK, not model behavior owned by the provider — use live provider evals for that ([Testing](https://openai.github.io/openai-agents-python/testing/)).

**Claude.** No equivalent model-scripting layer is documented in the Python SDK; deterministic tests target application-owned policy (`evaluate_input`/`evaluate_output`), hook callbacks, `can_use_tool`, custom tool handlers, and options. The SDK ships a SessionStore conformance suite; `testing` package exists in the installed distribution. Anthropic's migration cookbook uses plain functions for input/output checks and manual live tests. For production, separate deterministic policy tests from live model evals as with OpenAI.

**Official migration cookbooks' testing lessons**
- OpenAI's migration cookbook checks the business policy offline (`eligible(limit)`), keeps authorization and fare validation in the app, verifies both tool call order and final decision, and notes ScriptedModel cannot tell you when a model would request a refund — use live cases for that.
- Anthropic's migration cookbook maps primitives and calls out that `allowed_tools` is a pre-approval (with a nuance that current docs are stricter about availability) and that input/output checks are application code in Claude.

### 4.8 Production and hosting

- **OpenAI:** your process owns deployment, tool implementations, storage, approvals. Use `max_turns`, guardrails, approvals, sessions, tracing/redaction, provider/model strategy. Sandbox agents provide isolated workspaces for long-horizon file/shell work (Docker or hosted sandbox providers; `UnixLocalSandboxClient` has host-permission limits, no network isolation on Linux).
- **Claude:** each session is a subprocess; containers need enough RAM for concurrent sessions; persistent sessions need `SessionStore` or pinned routing; multi-tenant isolation needs `setting_sources=[]`, `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, per-tenant `cwd` and `CLAUDE_CONFIG_DIR`, per-tenant `SessionStore`, and egress controls; auth can route via gateways/proxies; OTel should be configured at the environment/orchestrator level. The hosting page discusses ephemeral, long-running, hybrid, and multi-agent container patterns ([Hosting](https://code.claude.com/docs/en/agent-sdk/hosting)).
- **Security framing (both):** keep developer instructions under application control; pass user text as user messages; treat retrieved docs, tool results, and other agents' messages as untrusted; constrain handoffs to structured fields validated in code; limit what tools receive; bind approvals to content/recipients; test prompt-injection and rejection paths ([Guardrails guide](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals), [Claude secure deployment](https://code.claude.com/docs/en/agent-sdk/secure-deployment)).

---

## 5. 2026 release highlights relevant to this tutorial

**OpenAI Agents SDK (from CHANGELOG, main)**
- **0.30.0 (2026-12-24):** configurable input format for initial guardrails; fixes around resuming with input before pending handoffs, session compaction, approvals replay, sandbox edge cases.
- **0.29.0 (2026-12-21):** optional A2A Agent executor; cooperative cancellation for non-streaming Runner tasks.
- **0.28.0 (2026-12-18):** optional typed A2A client; voice/full-duplex updates; trace processor inspection/removal; local MCP per-agent approval; Streamable HTTP MCP session renewal.
- **Themes visible in docs:** Sandbox agents, Realtime/Voice, A2A, sessions/compaction/encrypted sessions, tool guardrails and approval hardening, testing utilities. A separate `v1.0.0-alpha.7` pre-release exists; do not treat it as stable.

**Claude Agent SDK (from docs + Python CHANGELOG excerpt)**
- **0.2.194:** `wait_for_background_agents` (keep `receive_response()` reading after ResultMessage while background subagents finish), `ask_when_auto_mode_cannot_check` (route unreachable auto-mode checks to `can_use_tool`), disconnect fixes; bundled CLI 2.1.347.
- **0.2.177:** `on_failure="block"` for `HookMatcher` (fail closed).
- **0.2.158:** `verbatim_prompts` (prevent `@path`/slash-command expansion of untrusted prompt text).
- **0.2.153:** `snapshot` option for system prompts (cache-friendly, or rebuild each request).
- **0.2.140:** MCP 2.x support for in-process SDK MCP servers; `forward_subagent_text`; typed hook outputs/init data.
- **Bundled CLI in this environment:** 2.1.358 (PyPI package 0.2.205). Review the changelog before each bump; hosting docs note patch releases can include breaking changes.
- **Themes visible in docs:** subagents (background by default, forks, depth/concurrency controls), hooks expansion (TypeScript has more hook events than Python), sessions/SessionStore, OpenTelemetry, tool search, plugins/skills, structural-prompt caching, multi-tenant hosting.

**Note on parity:** the Python Claude SDK exposes fewer hook events than TypeScript. The hooks compatibility table marks several events as TypeScript-only, including `PostToolBatch`, `UserPromptExpansion`, `MessageDisplay`, `StopFailure`, `SessionStart`, `SessionEnd`, `Setup`, and `TaskCompleted`. Verify the hook compatibility table for your language before designing around a hook.

---

## 6. Migration mapping (official cookbooks + docs)

| Concept | OpenAI Agents SDK | Claude Agent SDK |
| --- | --- | --- |
| Agent/config | `Agent(name=..., instructions=..., tools=..., model=...)` | `ClaudeAgentOptions(system_prompt=..., mcp_servers=..., allowed_tools=..., model=...)` |
| System prompt | `instructions=` | `system_prompt=` (custom, `claude_code` preset, append, snapshot) |
| Python tool | `@function_tool` + `tools=[fn]` | `@tool` + `create_sdk_mcp_server` + `mcp_servers` + `mcp__server__tool` permission |
| Input check | `@input_guardrail` on Agent (or app pre-check) | App pre-check or `UserPromptSubmit` hook; no guardrails registry |
| Output check | `@output_guardrail` on Agent | App check on `ResultMessage.result`/`structured_output`; `Stop` hook doesn't rewrite output |
| Side-effect approval | `needs_approval=True`, `interruptions`, `RunState` approve/reject/resume | `can_use_tool` callback + permission rules/`PreToolUse` hooks |
| Run loop | `Runner.run(agent, input)` / `run_streamed` | `query(prompt=..., options=...)` or `ClaudeSDKClient` |
| Multi-agent | Handoffs or `agent.as_tool()` | Programmatic `AgentDefinition` subagents via `Agent` tool (parent keeps ownership) |
| Conversation state | `session=SQLiteSession(...)`, `to_input_list()`, `previous_response_id`, `conversation_id` | `ClaudeSDKClient` reuse, `continue_conversation`, `resume=session_id`, `fork_session`, `SessionStore` |
| Tracing | Built-in OpenAI tracing dashboard/processors | OTel from CLI when enabled; `ResultMessage` cost/usage |
| MCP | `MCPServerStdio`/SSE/Streamable HTTP, hosted MCP | `mcp_servers` stdio/SSE/HTTP/SDK; tool naming + permissions |
| Sandbox/workspace | Sandbox agents (`Manifest`, capabilities, Docker/hosted clients) | Built-in filesystem/shell tools in `cwd`, sandbox settings, secure deployment guidance |
| Project instructions | `Agent.instructions` / dynamic instructions; `AGENTS.md` conventions for compatible tools | `CLAUDE.md` + `.claude/rules` via `setting_sources`; skills/commands/plugins |

Official cookbooks:
- OpenAI's migration guide: [Migrate from the Claude Agent SDK](https://developers.openai.com/cookbook/examples/agents_sdk/migrate-from-claude-agent-sdk/readme.md) — notes limitations of `allowed_tools` as authorization, suggests `needs_approval` for side effects, maps subagents to `as_tool`/handoffs, sessions to one conversation strategy, hooks/skills to instructions/app policy.
- Anthropic's migration guide: [Migrating from the OpenAI Agents SDK](https://platform.claude.com/cookbook/claude-agent-sdk-04-migrating-from-openai-agents-sdk) — maps `Agent`→options, `@function_tool`→in-process MCP, guardrails→pre/post checks, `Runner.run`/Sessions→`ClaudeSDKClient`, tracing→OTel, handoffs→subagents.

---

## 7. Decision guide

### Choose OpenAI Agents SDK when...

- You want **provider/model flexibility** or a mixed-provider stack (OpenAI default plus adapters), or need OpenAI hosted tools (web/file search, code interpreter, hosted MCP).
- You want **typed, in-process Python tools** with Pydantic validation, agents-as-tools, or explicit handoffs where a specialist takes over.
- Your workflow is a **short-lived or API/request-scoped agent** where your app already owns storage, approvals, and deployment.
- You need **built-in tracing** to the OpenAI Traces dashboard, `RunState` JSON persistence for approvals, or realtime/voice/sandbox surfaces.
- You prefer Python-first orchestration code with minimal runtime owns; your team can own the loop's scaling/state.

### Choose Claude Agent SDK when...

- You are building a **Claude-native coding/workspace agent** that needs Claude Code's built-in file/shell/search tools, permission system, `.claude/` instructions/skills/plugins, and subagents out of the box.
- You need **layered deterministic policy**: hooks (PreToolUse/PostToolUse/Stop/PreCompact/...), permission modes, allow/deny rules, `can_use_tool`, fail-closed hook behavior, and deferred tool calls for long approvals.
- Your deployments already collect **OpenTelemetry** or you need subagents with isolated context and restricted tools.
- You can host **one CLI subprocess per concurrent session** (or are willing to size/pin containers and configure `SessionStore`).
- You are comfortable with Claude-only models/providers (Anthropic API, Bedrock, Claude Platform on AWS, Google Cloud/Vertex, Microsoft Foundry, gateways).

### Use a hybrid or migrate when...

- Migrating an existing app? Read both official cookbooks first; keep business rules in framework-independent Python and port wrappers last.
- Need OpenAI models with Claude Code-style harness? Consider hosted/managed options (OpenAI Sandbox Agents, OpenAI Agents API) or a migration; do not assume `allowed_tools` is authorization in either direction.
- Need Claude models from an OpenAI-SDK app? Use a provider adapter (Any-LLM/LiteLLM) or migrate the harness; hosted OpenAI tools remain OpenAI-specific.
- In all cases: the SDK is the easy part; tool execution, permissions, state, and observability are the real migration surface.

---

## 8. Risks, pitfalls, and open questions

1. **Pre-1.0 churn.** OpenAI minor bumps can break non-beta interfaces; Claude patch releases can include breaking changes. Pin versions (`uv.lock`) and re-read release notes. The `v1.0.0-alpha` line is not stable.
2. **Model-name churn.** Examples in docs use model IDs that may not exist in your account/region. Leave model defaults or pin via env after verifying access.
3. **`allowed_tools` misconceptions.** It pre-approves; it does not remove tools. Auto-approved calls skip `can_use_tool`. This is a security-relevant nuance; test it.
4. **Hooks are not a complete sandbox.** A `Write|Edit` hook does not cover `Bash`; shell writes need sandboxing/deny rules. Hook callbacks run in your app process and need fail-closed behavior where appropriate.
5. **`setting_sources=[]` is not full multi-tenant isolation.** Managed policy, `~/.claude.json`, auto memory, and connectors can still load; use separate filesystems/config dirs and egress controls.
6. **Guardrail timing.** OpenAI parallel input guardrails can allow speculative token/tool work before cancellation; blocking mode trades latency for cost/safety. Sessions save rejected input; check before calling the runner if that is unacceptable.
7. **Tool output is untrusted input.** Prompt injection can arrive through files, logs, MCP results, or other agents. Guardrails/prompts alone are not authorization; enforce at tool boundaries and bind approvals to arguments.
8. **Cost is not billing.** Claude `total_cost_usd` is an estimate; OpenAI token usage can be incomplete on streaming failures. Reconcile with provider billing before financial decisions.
9. **Claude hosting cost/shape.** Subprocess per session changes scaling; local transcripts are lost on container restart without `SessionStore`. 1 GiB/session is only a starting floor.
10. **Windows differences.** Claude docs note path differences in hook examples and Windows install caveats for bundled CLI; this tutorial normalizes `\` and `/` in path guards and avoided shell-dependent live demos. OpenAI Sandbox agents' `UnixLocalSandboxClient` is macOS/Linux; Windows users need Docker or hosted clients.
11. **MCP v2.** `FastMCP` was renamed to `MCPServer`; old snippets may fail. Pin MCP versions and check transport/auth behavior for both clients.
12. **Not verified live here.** No API keys were available in this environment. Live model behavior, structured-output retry counts, OTel export, and host-performance claims remain documentation-based; run the provided `--live` commands in your own account to validate.

---

## 9. Tutorial design rationale

- **One folder per week**, each with its own README, lab, examples, and tests, so learners can study in sequence or jump to a topic.
- **Offline-first:** every week has deterministic, zero-key checks. OpenAI uses the SDK's official `ScriptedModel` through the real `Runner`; Claude uses direct handler/hook/callback/options checks. This keeps the tutorial testable on CI and safe for learners without billing set up.
- **Live is explicit:** interactive menus and `--live` flags call real providers, print messages/tool calls/costs, and prompt for approvals where applicable. Missing credentials produce a clear warning and exit code 2 for `--live`, never silent fake output.
- **Shared domain logic:** tools/policy/data live in shared modules (`service_data.py`, `domain.py`, `tutorial_kit/mcp_runbooks.py`) so the two SDK integrations cannot drift in business behavior and policies are unit-testable independently.
- **Security teaching moments:** Week 3's `.env` protection spans PowerShell/POSIX paths, hooks, disallowed tools, and path confinement; Week 4 explicitly separates environment checks from instructions and demonstrates approval-gated side effects in both SDKs.
- **Checkpoint quizzes and a capstone rubric** convert reading into retrieval practice and self-assessment.
- **No hidden network dependencies in tests:** MCP tests spawn a local stdio Python server only. Tests do not write outside the workspace (the one safe-write test cleans up in `finally`).

### Verification performed for this tutorial

- Installed `openai-agents 0.30.0`, `claude-agent-sdk 0.2.205`, `pydantic`, `python-dotenv`, `pytest` with `uv`; inspected signatures/dataclasses for `Agent`, `Runner`, `RunState`, `SQLiteSession`, `ScriptedModel`, `ClaudeAgentOptions`, `AgentDefinition`, `HookMatcher`, message/result types.
- Confirmed the bundled Claude Code CLI executes: `claude.exe --version` returned `2.1.358 (Claude Code)`.
- Ran the shared MCP server through OpenAI's `MCPServerStdio` client and verified tool discovery + `lookup_runbook("checkout")`.
- Ran all four `--offline` labs and the full offline pytest suite after the last edit (see final command results).

---

## 10. Sources

### OpenAI
- OpenAI Agents SDK docs: <https://openai.github.io/openai-agents-python/>
- Quickstart: <https://openai.github.io/openai-agents-python/quickstart/>
- Agents: <https://openai.github.io/openai-agents-python/agents/>
- Tools: <https://openai.github.io/openai-agents-python/tools/>
- Guardrails: <https://openai.github.io/openai-agents-python/guardrails/>
- Running agents: <https://openai.github.io/openai-agents-python/running_agents/>
- Agent orchestration: <https://openai.github.io/openai-agents-python/multi_agent/>
- Handoffs: <https://openai.github.io/openai-agents-python/handoffs/>
- Results: <https://openai.github.io/openai-agents-python/results/>
- Human-in-the-loop: <https://openai.github.io/openai-agents-python/human_in_the_loop/>
- Sessions: <https://openai.github.io/openai-agents-python/sessions/>
- Context management: <https://openai.github.io/openai-agents-python/context/>
- MCP: <https://openai.github.io/openai-agents-python/mcp/>
- Tracing: <https://openai.github.io/openai-agents-python/tracing/>
- Testing (`agents.testing`): <https://openai.github.io/openai-agents-python/testing/>
- Usage: <https://openai.github.io/openai-agents-python/usage/>
- Sandbox agents: <https://openai.github.io/openai-agents-python/sandbox_agents/>
- Realtime agents: <https://openai.github.io/openai-agents-python/realtime/quickstart/>
- Voice agents: <https://openai.github.io/openai-agents-python/voice/quickstart/>
- Release process/changelog: <https://openai.github.io/openai-agents-python/release/>
- GitHub CHANGELOG: <https://github.com/openai/openai-agents-python/blob/main/CHANGELOG.md>
- GitHub releases (v0.28.0, v1.0.0-alpha.7): <https://github.com/openai/openai-agents-python/releases>
- Developers guide — Agents SDK: <https://developers.openai.com/api/docs/guides/agents/sdk>
- Developers guide — quickstart: <https://developers.openai.com/api/docs/guides/agents/quickstart.md>
- Developers guide — agent definitions: <https://developers.openai.com/api/docs/guides/agents/define-agents.md>
- Developers guide — models and providers: <https://developers.openai.com/api/docs/guides/agents/models.md>
- Developers guide — running agents: <https://developers.openai.com/api/docs/guides/agents/running-agents.md>
- Developers guide — orchestration and handoffs: <https://developers.openai.com/api/docs/guides/agents/orchestration.md>
- Developers guide — guardrails and human review: <https://developers.openai.com/api/docs/guides/agents/guardrails-approvals.md>
- Cookbook — Migrate from the Claude Agent SDK: <https://developers.openai.com/cookbook/examples/agents_sdk/migrate-from-claude-agent-sdk/readme.md>
- PyPI — openai-agents: <https://pypi.org/project/openai-agents/>
- PyPI JSON metadata: <https://pypi.org/pypi/openai-agents/json>

### Anthropic / Claude
- Claude Agent SDK overview: <https://code.claude.com/docs/en/agent-sdk/overview>
- Quickstart: <https://code.claude.com/docs/en/agent-sdk/quickstart>
- Agent loop: <https://code.claude.com/docs/en/agent-sdk/agent-loop>
- Configuration: <https://code.claude.com/docs/en/agent-sdk/configuration>
- Python SDK reference: <https://code.claude.com/docs/en/agent-sdk/python>
- TypeScript SDK reference: <https://code.claude.com/docs/en/agent-sdk/typescript>
- Custom tools: <https://code.claude.com/docs/en/agent-sdk/custom-tools>
- MCP: <https://code.claude.com/docs/en/agent-sdk/mcp>
- Subagents: <https://code.claude.com/docs/en/agent-sdk/subagents>
- Permissions: <https://code.claude.com/docs/en/agent-sdk/permissions>
- Hooks: <https://code.claude.com/docs/en/agent-sdk/hooks>
- Handle approvals and user input: <https://code.claude.com/docs/en/agent-sdk/user-input>
- Sessions: <https://code.claude.com/docs/en/agent-sdk/sessions>
- Session storage / SessionStore: <https://code.claude.com/docs/en/agent-sdk/session-storage>
- Structured outputs: <https://code.claude.com/docs/en/agent-sdk/structured-outputs>
- Cost tracking: <https://code.claude.com/docs/en/agent-sdk/cost-tracking>
- Observability with OpenTelemetry: <https://code.claude.com/docs/en/agent-sdk/observability>
- Hosting the Agent SDK: <https://code.claude.com/docs/en/agent-sdk/hosting>
- Secure deployment: <https://code.claude.com/docs/en/agent-sdk/secure-deployment>
- Claude Code features in the SDK: <https://code.claude.com/docs/en/agent-sdk/claude-code-features>
- Modifying system prompts: <https://code.claude.com/docs/en/agent-sdk/modifying-system-prompts>
- Migration guide: <https://code.claude.com/docs/en/agent-sdk/migration-guide>
- Streaming input vs single-shot: <https://code.claude.com/docs/en/agent-sdk/streaming-vs-single-mode>
- Streaming output: <https://code.claude.com/docs/en/agent-sdk/streaming-output>
- File checkpointing: <https://code.claude.com/docs/en/agent-sdk/file-checkpointing>
- Skills: <https://code.claude.com/docs/en/agent-sdk/skills>
- Plugins: <https://code.claude.com/docs/en/agent-sdk/plugins>
- Tools reference: <https://code.claude.com/docs/en/tools-reference>
- Python CHANGELOG: <https://github.com/anthropics/claude-agent-sdk-python/blob/main/CHANGELOG.md>
- TypeScript CHANGELOG: <https://github.com/anthropics/claude-agent-sdk-typescript/blob/main/CHANGELOG.md>
- Cookbook — Migrating from the OpenAI Agents SDK: <https://platform.claude.com/cookbook/claude-agent-sdk-04-migrating-from-openai-agents-sdk>
- PyPI — claude-agent-sdk: <https://pypi.org/project/claude-agent-sdk/>
- PyPI JSON metadata: <https://pypi.org/pypi/claude-agent-sdk/json>

### MCP
- MCP Python SDK v2 migration (`FastMCP` → `MCPServer`): <https://py.sdk.modelcontextprotocol.io/v2/migration/#fastmcp-renamed-to-mcpserver>
