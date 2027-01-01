# Week 2 — Tools, MCP, and Multi-Agent Orchestration

**Estimated time:** 5 study days × 8 hours = **40 hours** in the web UI Lesson tab (the lab itself takes 120–150 minutes) · **Folder:** `week_02_orchestration/` · **Lab:** `uv run python -m week_02_orchestration.lab`

Week 2 answers the next design question: *when one agent is not enough, who owns the answer?* You will implement all three common patterns and wire both SDKs to the same MCP server.

| File | Purpose |
| --- | --- |
| `openai_orchestration.py` | Handoff triage desk, manager + `agent.as_tool()` specialists, stdio MCP agent. |
| `claude_orchestration.py` | Read-only incident commander with programmatic subagents (`AgentDefinition`) and two MCP servers. |
| `sample_app/service.log`, `sample_app/runbook.md` | Fixture workspace Claude reads in the live demo. |
| `lab.py` | Offline/live demos, comparison, quiz. |
| `tests/test_week_02.py` | Offline tests for handoff, nested agents-as-tools, MCP, and Claude config. |

## Learning objectives

1. Choose between **handoff**, **agent-as-tool**, and **Claude subagent** based on ownership and context needs.
2. Register and restrict tools; explain why `allowed_tools` is a pre-approval list, not an availability limit.
3. Consume the same stdio MCP server from both SDKs.
4. Configure Claude subagents with isolated context and restricted tool sets.
5. Test multi-agent orchestration deterministically without API calls.

## Run it

```bash
uv run python -m week_02_orchestration.lab --offline
uv run python -m week_02_orchestration.lab              # interactive menu
uv run python -m week_02_orchestration.lab --live       # needs provider keys
uv run python -m week_02_orchestration.lab --quiz
uv run pytest week_02_orchestration/tests
```

## Three orchestration patterns

| Pattern | SDK | Who produces the final answer? | Best for |
| --- | --- | --- | --- |
| **Handoff** | OpenAI `handoffs=[agent]` or `handoff(agent)` | The receiving specialist owns the conversation; `result.last_agent` names it. | Support/ops routing where the specialist should talk to the user next. |
| **Agents as tools** | OpenAI `agent.as_tool(tool_name=..., tool_description=...)` | The manager stays in control and synthesizes. | Bounded helpers (summarize, classify, analyze) called inside one stable workflow. |
| **Subagents** | Claude `AgentDefinition` + `Agent` tool | The main agent stays in control; each subagent returns a final report. | Context isolation, parallelizable analysis, specialized prompts/tool sets. |

OpenAI handoffs are represented to the model as tools named `transfer_to_<agent_name>` by default; passing a plain `Agent` uses its `handoff_description` as routing guidance. A manager using `as_tool()` keeps ownership, and approvals inside nested agents still surface on the outer run ([OpenAI orchestration](https://developers.openai.com/api/docs/guides/agents/orchestration), [Handoffs](https://openai.github.io/openai-agents-python/handoffs/), [Human-in-the-loop](https://openai.github.io/openai-agents-python/human_in_the_loop/)).

Claude has no direct handoff primitive in the SDK; the main agent delegates through the `Agent` tool to defined subagents. Programmatic definitions are recommended for SDK apps. A subagent gets its own system prompt and context, receives only its final report back in the parent, and can have a restricted `tools` list ([Claude subagents](https://code.claude.com/docs/en/agent-sdk/subagents)).

### What the offline demos prove

- `offline_handoff_demo()` scripts a call to `transfer_to_network_specialist`. The real Runner switches to the specialist; `result.last_agent.name` is `"Network specialist"`.
- `offline_manager_demo()` scripts `analyze_logs` → nested specialist reply → manager synthesis. That is three model calls, and the top-level `last_agent` stays `"Incident commander"`.
- `offline_mcp_demo()` launches the shared stdio MCP server (`tutorial_kit/mcp_runbooks.py`) and calls `lookup_runbook("checkout")` through the Agents SDK MCP client.
- Claude's offline demo validates subagent definitions, read-only tool restrictions, MCP server wiring, and the in-process `get_latency` handler.

Deterministic scripts verify **your orchestration plumbing**, not whether a live model picks the right specialist. Repeat the live demos when changing models or prompts.

## MCP: one server, two clients

`tutorial_kit/mcp_runbooks.py` uses the MCP Python SDK v2 `MCPServer` API (the v1 `FastMCP` name was renamed in v2) and exposes one read-only tool, `lookup_runbook(service)`.

**OpenAI** — `MCPServerStdio` is used as an async context manager; tools appear to the agent by their server tool names:

```python
server = MCPServerStdio(params={"command": sys.executable, "args": [str(RUNBOOK_SERVER)]}, name="runbooks")
async with server:
    agent = Agent(name="Runbook helper", mcp_servers=[server], instructions="...")
    result = await Runner.run(agent, "What should we check before restarting checkout?")
```

**Claude** — external stdio servers are passed in `mcp_servers`; MCP tools require explicit permission, using the `mcp__<server>__<tool>` naming convention:

```python
mcp_servers={
    "ops": ops_server,  # in-process SDK MCP server
    "runbooks": {"type": "stdio", "command": sys.executable, "args": [str(RUNBOOK_SERVER)]},
},
allowed_tools=["mcp__ops__get_latency", "mcp__runbooks__lookup_runbook", ...],
```

Both SDKs also support Streamable HTTP and SSE MCP servers. OpenAI additionally supports hosted MCP tools (executed by the Responses API on OpenAI's side, so the server must be publicly reachable) ([OpenAI MCP](https://openai.github.io/openai-agents-python/mcp/), [Claude MCP](https://code.claude.com/docs/en/agent-sdk/mcp)).

## Claude subagents in this week's design

```python
agents={
    "log_analyst": AgentDefinition(
        description="Log analysis specialist. Use for reading log files and finding root causes.",
        prompt="You are a log analysis specialist...",
        tools=["Read", "Grep", "Glob"],
        model="inherit",
    ),
    "runbook_writer": AgentDefinition(description="...", prompt="...", tools=["Read", "Glob"], model="inherit"),
}
```

- `tools` on `AgentDefinition` restricts **availability** for that subagent. Listing a tool does not pre-approve it.
- `Agent` must be in the main session's `allowed_tools` to pre-approve subagent invocation; the agent is otherwise still available and would fall through to permission handling.
- The main session is deliberately read-only: `disallowed_tools=["Bash", "Write", "Edit", "NotebookEdit"]`.
- Subagents run in the background by default; Claude waits when the next action needs their report. Prompt with "delegate ... and wait for the result" or use foreground behavior if your workflow depends on immediate completion.

## Exercises

1. **Add a specialist.** Add a `payments_specialist` handoff to the OpenAI triage agent and a matching test with a scripted call to `transfer_to_payments_specialist`.
2. **Restrict deeper.** Remove `Glob` from `runbook_writer` and explain which tasks it can still do. Add a subagent that is *not* allowed to read files at all.
3. **Manager vs handoff.** Change the OpenAI triage agent so it stays in control and calls `network_specialist.as_tool(...)`. Compare trace shape and final output ownership.
4. **MCP approval.** Launch the runbook agent with an MCP server configured with approval required (see OpenAI MCP approval policies and Claude's `can_use_tool`), and verify the run pauses until a decision.
5. **Tool search.** Read Claude's tool-search docs and explain when deferring thousands of tool schemas matters for context usage.

## Checkpoint answers

| # | Answer | Why |
| --- | --- | --- |
| 1 | A | Handoffs transfer conversation ownership; `as_tool()` keeps the manager in charge. |
| 2 | B | Handoffs are exposed to the model as tools such as `transfer_to_network_specialist`. |
| 3 | B | Each non-fork subagent is a separate agent instance with its own context; only its report returns. |
| 4 | A | `@tool` + `create_sdk_mcp_server()` creates an in-process MCP server with no subprocess. |
| 5 | B | Current docs: `allowed_tools` pre-approves; use `disallowed_tools` or the `tools` list to limit availability. |

## Sources

- OpenAI orchestration and handoffs: <https://developers.openai.com/api/docs/guides/agents/orchestration.md>
- OpenAI handoffs reference: <https://openai.github.io/openai-agents-python/handoffs/>
- OpenAI tools (agents as tools): <https://openai.github.io/openai-agents-python/tools/>
- OpenAI MCP: <https://openai.github.io/openai-agents-python/mcp/>
- Claude subagents: <https://code.claude.com/docs/en/agent-sdk/subagents>
- Claude custom tools: <https://code.claude.com/docs/en/agent-sdk/custom-tools>
- Claude MCP: <https://code.claude.com/docs/en/agent-sdk/mcp>
- Claude tools reference: <https://code.claude.com/docs/en/tools-reference>
- Claude permissions (allow/deny semantics): <https://code.claude.com/docs/en/agent-sdk/permissions>
- MCP Python SDK v2 migration note (`FastMCP` → `MCPServer`): <https://py.sdk.modelcontextprotocol.io/v2/migration/#fastmcp-renamed-to-mcpserver>
