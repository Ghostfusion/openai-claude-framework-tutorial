# Week 3 — Control, Safety, Memory, and Cost

**Estimated time:** 5 study days × 8 hours = **40 hours** in the web UI Lesson tab (the lab itself takes 120–150 minutes) · **Folder:** `week_03_control_memory/` · **Lab:** `uv run python -m week_03_control_memory.lab`

This week is about everything between "the model wants to act" and "the action is allowed to happen": guardrails, approvals, permissions, hooks, sessions, and cost visibility.

| File | Purpose |
| --- | --- |
| `openai_control.py` | Input/output guardrails, `needs_approval=True` interrupt, `RunState` JSON round-trip, `SQLiteSession`, live approval loop. |
| `claude_control.py` | Layered permissions, `PreToolUse`/`PostToolUse` hooks, `can_use_tool` approval callback, in-process write tool confined to a workspace, `ClaudeSDKClient` session. |
| `workspace/README.md` | The only directory the Claude live demo uses. |
| `lab.py`, `tests/test_week_03.py` | Interactive lab and deterministic offline tests. |

## Learning objectives

1. Place OpenAI input, output, and tool guardrails correctly and explain tripwires vs blocking mode.
2. Pause an OpenAI run on a sensitive tool, persist `RunState`, approve/reject, and resume the *same* call.
3. Explain Claude's permission evaluation order and the difference between `allowed_tools`, `disallowed_tools`, `permission_mode`, and `can_use_tool`.
4. Write a fail-closed `PreToolUse` hook and an audit `PostToolUse` hook; block `.env` writes on both Windows and POSIX paths.
5. Carry conversation state across turns in both SDKs and interpret each SDK's usage/cost fields honestly.

## Run it

```bash
uv run python -m week_03_control_memory.lab --offline
uv run python -m week_03_control_memory.lab              # interactive menu
uv run python -m week_03_control_memory.lab --live       # needs provider keys; approval prompts are interactive
uv run python -m week_03_control_memory.lab --quiz
uv run pytest week_03_control_memory/tests
```

## OpenAI Agents SDK: guardrails and approvals

### Guardrails

- **Input guardrails** check the initial input (and input staged before resume); with `run_in_parallel=True` (default) they run alongside the agent, while `run_in_parallel=False` blocks before the model starts. Choose blocking mode when starting the main model is expensive or side-effecting.
- **Output guardrails** check the candidate answer on the agent that produced it, before the runner accepts it.
- **Tool guardrails** run around each guarded function-tool invocation; use them instead of agent-level checks when managers/handoffs/nested agents make side effects.
- Input/output guardrails do **not** cover every tool call in a multi-agent workflow. Put validation next to the tool that causes the side effect.

Tripwire → `InputGuardrailTripwireTriggered` / `OutputGuardrailTripwireTriggered`. Catch client errors separately: a guardrail service can fail before returning a verdict. If you pass a session, the runner saves the initial user input even when an input guardrail rejects it; check sensitive input before calling the runner if it must never reach storage ([OpenAI guardrails](https://openai.github.io/openai-agents-python/guardrails/)).

> In this tutorial `run_in_parallel=False` is used so the input test proves `model.calls == 0`; that is a deliberate cost/safety tradeoff, not the default.

### Approval lifecycle

1. Tool declares `needs_approval=True` (or a callable policy).
2. Runner records an interruption and pauses **before** executing the tool.
3. `result.interruptions` contains items with `name`, `tool_name`, `arguments`, `call_id`.
4. Approve/reject on `RunState`; serialize with `state.to_json()` (async `RunState.from_json(agent, payload)` to restore).
5. `Runner.run(agent, state)` resumes the same run. Do not start a fresh user turn.

`RunState.from_json` is **async** in `openai-agents 0.30.0`; the tutorial awaits it. Serialized state includes pending calls/approvals, so treat it as trusted application data and store it accordingly ([OpenAI HITL](https://openai.github.io/openai-agents-python/human_in_the_loop/)).

### Sessions

OpenAI's four conversation strategies: local replay (`result.to_input_list()`), `session=...` (SQLite/Redis/SQLAlchemy/MongoDB/Dapr/encrypted built-ins), `conversation_id`, or `previous_response_id`. Pick one per conversation; mixing local replay with server-managed state can duplicate context. `SQLiteSession` works with `:memory:` or a file path ([OpenAI sessions](https://openai.github.io/openai-agents-python/sessions/), [Running agents](https://developers.openai.com/api/docs/guides/agents/running-agents)).

## Claude Agent SDK: permissions, hooks, and sessions

### Permission evaluation order

When Claude requests a tool, Claude Code evaluates:

1. **Hooks** — `PreToolUse` can deny, allow, ask, defer, or modify input. A hook `allow` does not override deny/ask rules.
2. **Deny rules** — `disallowed_tools` and settings deny rules; these apply even in `bypassPermissions` and even after a hook `allow`.
3. **Ask rules** — go to `can_use_tool` (or denied in `dontAsk`).
4. **Permission mode** — `default`, `acceptEdits`, `plan`, `dontAsk`, `bypassPermissions`, `auto`.
5. **Allow rules** — `allowed_tools` and settings allow rules pre-approve.
6. **`can_use_tool` callback** — last chance for interactive allow/deny and input modification.

Key consequences ([Claude permissions](https://code.claude.com/docs/en/agent-sdk/permissions)):

- `allowed_tools=["Read"]` does **not** remove other tools. Use `disallowed_tools` or the `tools` list to limit availability.
- Auto-approved calls (allow rules, `acceptEdits`, `bypassPermissions`) skip `can_use_tool`. If you need to inspect those calls, use a `PreToolUse` hook.
- In `dontAsk`, calls that would prompt are denied without calling `can_use_tool`; pair it with allow rules for locked-down agents.
- Root/subagent inheritance has exceptions: plan mode applies to subagents too, and `bypassPermissions` is not applied to subagents in some versions; read the warning in the permissions docs before granting broad modes.

### Hooks in this lab

```python
hooks={
    "PreToolUse": [
        HookMatcher(matcher="Write|Edit", hooks=[protect_sensitive_files], on_failure="block")
    ],
    "PostToolUse": [
        HookMatcher(matcher="Write|Edit", hooks=[audit_tool_use])
    ],
}
```

- `protect_sensitive_files` checks the basename and path segments, replacing `\` with `/` so Windows and POSIX paths are handled. It denies `.env`, `.env.local`, `secrets.json`, `credentials.json`, `id_rsa`, `id_ed25519`, and any path under a `secrets/` directory; `.env.example` and `.env.sample` remain allowed.
- `on_failure="block"` makes a crashing/malformed guard fail closed. Without it, most hook failures are treated as "no decision".
- A `Write|Edit` matcher does not catch `Bash` writing `.env`; the lab removes `Bash` with `disallowed_tools`. For shell writes in real systems, enable Bash sandboxing and filesystem deny rules too ([Claude hooks](https://code.claude.com/docs/en/agent-sdk/hooks)).
- The custom `write_incident_note` MCP tool is deliberately **not** in `allowed_tools`, so it must reach `can_use_tool`. Its handler independently refuses traversal and protected names.

### `can_use_tool`

Return `PermissionResultAllow(updated_input=...)` or `PermissionResultDeny(message=...)`. The deny message goes back to Claude as the tool result, so Claude can adjust. Bind approvals to the exact arguments you saw; if a request changes, ask again ([Claude user input](https://code.claude.com/docs/en/agent-sdk/user-input)).

### Sessions and cost

- `query()` creates a new session by default; `continue_conversation=True` picks the most recent in the cwd; `resume=session_id` resumes a specific one; `fork_session` copies history into a new branch. `ClaudeSDKClient` tracks the session across turns in one process.
- Claude stores JSONL transcripts under `~/.claude/projects/<encoded-cwd>/` (or `$CLAUDE_CONFIG_DIR/projects/`). Sessions persist conversation, not filesystem changes; use file checkpointing for edits. For cross-host/serverless resumes, configure a `SessionStore` ([Claude sessions](https://code.claude.com/docs/en/agent-sdk/sessions), [Hosting](https://code.claude.com/docs/en/agent-sdk/hosting)).
- `ResultMessage.usage` covers the main loop; it **excludes subagent tokens**. `model_usage` includes subagents by model. `total_cost_usd` is a **client-side estimate** from a bundled price table, not authoritative billing; use it for development insight and budgets, not invoices ([Claude cost tracking](https://code.claude.com/docs/en/agent-sdk/cost-tracking)).

## OpenAI observability

Tracing is enabled by default. Disable it globally with `OPENAI_AGENTS_DISABLE_TRACING=1` or `set_tracing_disabled(True)`, or per run with `RunConfig(tracing_disabled=True)` (the offline demos do this so tests do not upload trace activity when a key exists). In `live_demo()`, tracing stays on; find the `week3-control-live` workflow in the Traces dashboard. Tracing is unavailable for ZDR organizations ([OpenAI tracing](https://openai.github.io/openai-agents-python/tracing/)).

## Exercises

1. **Output guardrail with typed output.** Extend the guardrail to inspect a Pydantic `IncidentSummary` field as well as a string; remember tool errors can produce string outputs.
2. **Approval policy callable.** Replace `needs_approval=True` with an async policy that requires approval only when the requested service is `checkout` or `payments`.
3. **Hook bypass test.** Add a test proving the `.env` hook does *not* match `incident-note.md` and a test proving `is_protected_path` handles mixed-case Windows paths.
4. **Budget cap.** Set Claude `max_budget_usd=0.25` and explain why spend can exceed the cap by one response plus running subagents (budget headroom).
5. **Session resume.** Capture the Claude `session_id` from a run, then start a second `query()` with `resume=session_id` and a follow-up question. Explain why the second call sees the first turn's context.

## Checkpoint answers

| # | Answer | Why |
| --- | --- | --- |
| 1 | A | A triggered input guardrail raises and withholds the result; blocking mode prevents the model from starting. |
| 2 | B | Approvals are paused runs resumed from `RunState`, optionally after JSON round-trip. |
| 3 | A | `allowed_tools` is pre-approval, not availability; use `disallowed_tools`/`tools` to remove tools. |
| 4 | B | Programmatic hooks run in your app process and return decisions such as `deny`. |
| 5 | B | Claude's cost fields are estimates, not authoritative billing. |

## Sources

- OpenAI guardrails: <https://openai.github.io/openai-agents-python/guardrails/>
- OpenAI human-in-the-loop: <https://openai.github.io/openai-agents-python/human_in_the_loop/>
- OpenAI sessions: <https://openai.github.io/openai-agents-python/sessions/>
- OpenAI tracing: <https://openai.github.io/openai-agents-python/tracing/>
- OpenAI results/state: <https://openai.github.io/openai-agents-python/results/>
- Claude permissions: <https://code.claude.com/docs/en/agent-sdk/permissions>
- Claude hooks: <https://code.claude.com/docs/en/agent-sdk/hooks>
- Claude user input / approvals: <https://code.claude.com/docs/en/agent-sdk/user-input>
- Claude sessions: <https://code.claude.com/docs/en/agent-sdk/sessions>
- Claude cost tracking: <https://code.claude.com/docs/en/agent-sdk/cost-tracking>
