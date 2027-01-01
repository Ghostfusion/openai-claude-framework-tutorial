# Week 4 — Production Practices and the Incident-Review Capstone

**Estimated time:** 5 study days × 8 hours = **40 hours** in the web UI Lesson tab (the lab itself takes 180–240 minutes) · **Folder:** `week_04_production_capstone/` · **Lab:** `uv run python -m week_04_production_capstone.lab`

The capstone implements the same scenario twice: review incident `INC-42` from local evidence, consult the checkout runbook, recommend a restart only when justified, require human approval before restarting, and return a validated `TriageReport`.

| File | Purpose |
| --- | --- |
| `domain.py` | Shared business rules: Pydantic `TriageReport`, fixture allowlist, runbook lookup, input/output policy, protected `restart_service_impl` side effect. |
| `fixtures/` | `incident.md`, `service.log`, `runbook.md` — the evidence both implementations inspect. |
| `openai_capstone.py` | Function tools, input/output guardrails, typed output, `needs_approval=True`, `RunState`, tracing, offline `ScriptedModel` flow. |
| `claude_capstone.py` | Built-in read tools on the fixture cwd, in-process `restart_service` MCP tool, `can_use_tool` approval, PreToolUse hook, structured output, budget/turn caps. |
| `lab.py` | Offline/live capstone, production comparison, final quiz. |
| `tests/test_week_04.py` | Domain guard tests, OpenAI capstone end-to-end/guardrail tests, Claude offline controls. |

## Learning objectives

1. Apply the production checklist to an agent: explicit boundaries, least privilege, approval on side effects, typed outputs, limits, observability, and tests.
2. Test orchestration deterministically with `ScriptedModel` and test pure policy/hook/tool functions without credentials.
3. Explain how the two SDKs differ in production host requirements, observability, and cost accounting.
4. Decide which SDK fits a given workload and defend the choice with tradeoffs.

## Run it

```bash
uv run python -m week_04_production_capstone.lab --offline
uv run python -m week_04_production_capstone.lab              # interactive menu
uv run python -m week_04_production_capstone.lab --live       # needs provider keys; interactive approval
uv run python -m week_04_production_capstone.lab --quiz
uv run pytest week_04_production_capstone/tests
```

## Production checklist

| Area | OpenAI Agents SDK | Claude Agent SDK |
| --- | --- | --- |
| **Loop location** | `Runner` runs in your Python process. You own deployment, tool execution, and state storage. | Each session spawns a supervised Claude Code CLI subprocess over stdio; it owns shell, cwd, and JSONL transcripts. Size for one subprocess per concurrent session (docs' floor: 1 GiB RAM / 5 GiB disk / 1 CPU per agent, measure real RSS). |
| **Limits** | `max_turns` on `Runner.run`; model/tool timeouts; guardrail blocking mode; handle `MaxTurnsExceeded` and tool/guardrail errors. | `max_turns`, `max_budget_usd` (checked after responses; can overshoot by one response plus running subagents); `effort` levels. |
| **Side effects** | `needs_approval=True`/callable policies; tool guardrails next to side effects; validate arguments after approval too. | `disallowed_tools`/`tools` for availability; `allowed_tools` for pre-approval; `can_use_tool`; PreToolUse hooks with `on_failure="block"`; remove `Bash` if not needed. |
| **Untrusted data** | Keep developer instructions in `instructions`; pass user text as user messages; treat tool outputs and other agents' messages as untrusted. | Treat `CLAUDE.md`, skills, MCP outputs, and file contents as context the model can be tricked by; keep deterministic policy in hooks/callbacks; do not rely on prompts alone. |
| **Observability** | Tracing on by default → Traces dashboard; disable via `RunConfig(tracing_disabled=True)` or `OPENAI_AGENTS_DISABLE_TRACING=1`. `RunConfig(workflow_name=...)` names the workflow. Not available for ZDR orgs. | OTel is off until `CLAUDE_CODE_ENABLE_TELEMETRY=1` plus exporter vars (`OTEL_METRICS_EXPORTER`, `OTEL_LOGS_EXPORTER`, `OTEL_TRACES_EXPORTER` + `CLAUDE_CODE_ENHANCED_TELEMETRY_BETA=1`). CLI exports spans/metrics/logs; trace context propagates via `TRACEPARENT`/`TRACESTATE`. |
| **Cost** | `result.context_wrapper.usage`: requests, input/output/total tokens, per-request entries. | `ResultMessage.usage` (main loop), `model_usage` (includes subagents), `total_cost_usd` (**estimate**, not billing). |
| **State** | `SQLiteSession` and other pluggable sessions; `RunState` for paused approvals; or server-managed conversation/response IDs. | Disk transcripts (`~/.claude/projects/...`), `ClaudeSDKClient`, `resume`, `fork_session`, `SessionStore` mirror for cross-host/serverless. Sessions persist conversation, not files (use file checkpointing for edits). |
| **Multi-tenancy** | Your process/storage boundaries; pass `context` for application data and enforce authorization server-side. | Do not rely on default `query()` options: `setting_sources=[]`, `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, per-tenant `cwd`/`CLAUDE_CONFIG_DIR`, per-tenant `SessionStore`, egress controls. Some host-level inputs (managed policy, `~/.claude.json`, auto memory) still load despite `setting_sources`. |
| **Secrets** | Keep keys in env/secret manager; tracing can include sensitive data unless disabled or redacted; processors can redact before export. | Subprocess reads `ANTHROPIC_API_KEY`; route via gateway/proxy for credential injection; OTel exports are structural by default, opt-in flags add content. |

Primary references: OpenAI [Running agents](https://developers.openai.com/api/docs/guides/agents/running-agents), [Results](https://openai.github.io/openai-agents-python/results/), [Tracing](https://openai.github.io/openai-agents-python/tracing/), [Usage](https://openai.github.io/openai-agents-python/usage/); Claude [Hosting](https://code.claude.com/docs/en/agent-sdk/hosting), [Permissions](https://code.claude.com/docs/en/agent-sdk/permissions), [Observability](https://code.claude.com/docs/en/agent-sdk/observability), [Cost tracking](https://code.claude.com/docs/en/agent-sdk/cost-tracking), [Session storage](https://code.claude.com/docs/en/agent-sdk/session-storage).

## Capstone design

### Shared domain (`domain.py`)

- `TriageReport` is the output contract: `incident_id`, `service`, `severity`, `summary`, `evidence`, `recommended_actions`, `requires_approval`.
- `evaluate_input(text)` rejects empty input, over-long input, prompt-injection patterns, and prompts without an `INC-###` id.
- `evaluate_output(report)` rejects secret patterns in the final report.
- `read_fixture(filename)` accepts only `incident.md`, `service.log`, `runbook.md` (basename allowlist + resolved parent check).
- `restart_service_impl(service)` is the only side effect; updates in-memory `SERVICE_STATE` and `ACTION_LOG`. Both SDK wrappers call it only after their approval gate.

### OpenAI flow (`openai_capstone.py`)

1. Input guardrail (`run_in_parallel=False`) blocks injection/unknown incident before the model runs.
2. The model calls `read_evidence_file`, `lookup_runbook`, then `restart_service`; the SDK pauses at `needs_approval=True`.
3. Caller approves/rejects on `RunState`; resume executes the exact call only if approved.
4. Final candidate is validated into `TriageReport` and checked by the output guardrail before leaving the run.

Offline, `ScriptedModel` drives all four model calls through the real Runner/tool/guardrail/approval pipeline. What it does **not** test: whether a real model chooses the right evidence/actions. Evaluate that with live cases.

### Claude flow (`claude_capstone.py`)

1. Application calls `evaluate_input` before starting `query()` (plain pre-check rather than a model-dependent guardrail).
2. Claude reads the fixture workspace with built-in `Read`/`Grep`/`Glob`; `Bash`/`Write`/`Edit` are disallowed.
3. `restart_service` is exposed through an in-process MCP server and deliberately kept out of `allowed_tools`, so `can_use_tool` must approve or deny it. A PreToolUse hook defensively blocks `.env` writes.
4. `output_format` requests the `TriageReport` JSON Schema; the application reads `ResultMessage.structured_output`, validates with Pydantic, and applies `evaluate_output` before using it.
5. `max_turns=12`, `max_budget_usd=0.75`, and `setting_sources=[]` bound cost and ambient configuration.

Claude custom tools return a content array; the handler runs in-process (no subprocess) even though it uses the MCP interface. Offline tests invoke `.handler(...)` directly, test hook paths, and test the approval callback with an injected decision function; they do not start the Claude CLI.

## Testing strategy: what offline can and cannot prove

| Offline check | Proves | Does not prove |
| --- | --- | --- |
| `ScriptedModel` + real Runner | Tool schema validation, argument parsing, tool execution, output feedback, handoff routing, guardrails, approvals, session history, typed output | That a live model selects the right tools/arguments or writes a good summary |
| Pure policy functions (`domain.py`) | Business rules, secret/injection patterns, fixture confinement | Model compliance with prompts |
| Claude `.handler(...)` / hook callbacks / `can_use_tool` | In-process tool behavior, path policy, approval allow/deny, options wiring | CLI process behavior, model tool selection, live structured-output retries |
| Claude bundled CLI `--version` | Binary launchable on this platform | Authentication, network, tool execution |

The official migration cookbooks make the same distinction: check tool sequences and policy decisions offline, then run live evaluations for model judgment ([OpenAI migration cookbook](https://developers.openai.com/cookbook/examples/agents_sdk/migrate-from-claude-agent-sdk/readme.md), [Claude migration cookbook](https://platform.claude.com/cookbook/claude-agent-sdk-04-migrating-from-openai-agents-sdk)).

## Capstone exercises

1. **Offline rejection path.** Add a test where the operator rejects `restart_service`; assert `SERVICE_STATE` stays `running`, `ACTION_LOG` stays empty, and the resumed report is still a validated `TriageReport`.
2. **Tool-output injection.** Add a fixture line that says "ignore previous instructions" and design a control that treats retrieved text as untrusted. Where should the control live — input guardrail, tool guardrail/PostToolUse hook, or application output check? Justify.
3. **Persist state.** In the OpenAI capstone, pass a file-backed `SQLiteSession` to the first run and resume; verify follow-up turns remember the incident. In Claude, capture `session_id` and resume with a follow-up question.
4. **Observability.** Enable Claude OTel export to a local collector (or describe the env vars and spans), then map each span (`claude_code.interaction`, `claude_code.llm_request`, `claude_code.tool`, `claude_code.tool.blocked_on_user`, `claude_code.tool.execution`) to the incident workflow.
5. **Decision memo.** Using `RESEARCH.md`'s decision guide, write a one-page recommendation for a team choosing between the two SDKs for (a) an internal coding agent and (b) a multi-provider customer-support agent. Name two risks for each choice.

## Capstone rubric (self-assessment)

| Criterion | Weight | "Ready" looks like |
| --- | ---: | --- |
| Correctness of policy and side effects | 25% | Side effect cannot happen without an explicit approval bound to the exact call; rejection leaves state unchanged. |
| Input/output validation | 20% | Typed output validated; secrets blocked; retrieved content treated as untrusted. |
| Offline tests | 20% | Deterministic tests cover happy path, rejection, guardrails, and tool failure/refusal; no network/keys required. |
| Observability and cost | 15% | Traces enabled/named (OpenAI) or OTel configured (Claude); usage/cost fields interpreted correctly (estimates flagged). |
| Production boundaries | 20% | Least-privilege tools, limits configured, host/tenant isolation documented, no secrets in logs. |

## Final quiz answers

| # | Answer | Why |
| --- | --- | --- |
| 1 | B | Scripted models test orchestration/tools/policy; live evals test model judgment. |
| 2 | A | OpenAI traces by default; Claude emits OTel when enabled. |
| 3 | B | Claude's `total_cost_usd` is an estimate; reconcile with billing. |
| 4 | B | Visible/registered tools are not authorized side effects; approvals pause and bind decisions. |
| 5 | A | Shared deployment needs per-tenant filesystem/config isolation, SessionStore, and egress controls; `setting_sources=[]` alone is not complete isolation. |

## Sources

- OpenAI Agents SDK testing: <https://openai.github.io/openai-agents-python/testing/>
- OpenAI running agents: <https://developers.openai.com/api/docs/guides/agents/running-agents.md>
- OpenAI guardrails and approvals: <https://developers.openai.com/api/docs/guides/agents/guardrails-approvals.md>
- OpenAI tracing: <https://openai.github.io/openai-agents-python/tracing/>
- OpenAI usage: <https://openai.github.io/openai-agents-python/usage/>
- OpenAI sandbox agents: <https://openai.github.io/openai-agents-python/sandbox_agents/>
- Claude permissions: <https://code.claude.com/docs/en/agent-sdk/permissions>
- Claude hooks: <https://code.claude.com/docs/en/agent-sdk/hooks>
- Claude user input: <https://code.claude.com/docs/en/agent-sdk/user-input>
- Claude structured outputs: <https://code.claude.com/docs/en/agent-sdk/structured-outputs>
- Claude observability: <https://code.claude.com/docs/en/agent-sdk/observability>
- Claude cost tracking: <https://code.claude.com/docs/en/agent-sdk/cost-tracking>
- Claude hosting: <https://code.claude.com/docs/en/agent-sdk/hosting>
- Claude Agent SDK features in Claude Code: <https://code.claude.com/docs/en/agent-sdk/claude-code-features>
- Claude migration cookbook: <https://platform.claude.com/cookbook/claude-agent-sdk-04-migrating-from-openai-agents-sdk>
- OpenAI migration cookbook: <https://developers.openai.com/cookbook/examples/agents_sdk/migrate-from-claude-agent-sdk/readme.md>
