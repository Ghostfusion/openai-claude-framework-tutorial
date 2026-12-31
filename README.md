# OpenAI Agents SDK × Claude Agent SDK — A 4-Week Interactive Tutorial

A hands-on, offline-first course comparing the two most prominent code-first agent SDKs. Each week is a self-contained tutorial folder with its own lesson, runnable lab, worked examples, and deterministic tests.

**Version snapshot:** verified against `openai-agents 0.30.0` and `claude-agent-sdk 0.2.205` (bundled Claude Code CLI `2.1.358`) on 2026-12-31. Both SDKs are pre-1.0 and change frequently; check the linked release notes before upgrading. The full comparison and source list live in [`RESEARCH.md`](RESEARCH.md).

## Course map

| Week | Tutorial folder | Theme | You build | Lab command |
| --- | --- | --- | --- | --- |
| 1 | [`week_01_foundations/`](week_01_foundations/README.md) | Foundations | First agent in each SDK, function tools vs in-process MCP tools, typed output | `uv run python -m week_01_foundations.lab` |
| 2 | [`week_02_orchestration/`](week_02_orchestration/README.md) | Tools, MCP & orchestration | OpenAI handoffs + agents-as-tools, shared stdio MCP server, Claude subagents | `uv run python -m week_02_orchestration.lab` |
| 3 | [`week_03_control_memory/`](week_03_control_memory/README.md) | Control, safety & memory | Guardrails, approvals/HITL, permissions, hooks, sessions, cost | `uv run python -m week_03_control_memory.lab` |
| 4 | [`week_04_production_capstone/`](week_04_production_capstone/README.md) | Production & capstone | Observability, testing, incident-review capstone in both SDKs | `uv run python -m week_04_production_capstone.lab` |

Every folder contains:

- `README.md` — objectives, concept briefing with official sources, guided walkthrough, exercises, checkpoint answers.
- `lab.py` — interactive menu plus `--offline`, `--live`, and `--quiz` modes.
- Worked example modules (for example `openai_basics.py`, `claude_basics.py`).
- `tests/` — offline tests covering the week's mechanics.

Shared pieces live in [`tutorial_kit/`](tutorial_kit): terminal UI helpers, `.env`/credential checks, Claude message rendering, and `mcp_runbooks.py` (a stdio MCP server used by both SDKs in Week 2).

## Quick start

Requires Python 3.14+ and [uv](https://docs.astral.sh/uv/) (the repo already has `.python-version` and `uv.lock`).

```bash
uv sync

# 1) Run everything offline — no API keys needed
uv run python -m week_01_foundations.lab --offline
uv run python -m week_02_orchestration.lab --offline
uv run python -m week_03_control_memory.lab --offline
uv run python -m week_04_production_capstone.lab --offline

# 2) Run the offline test suite
uv run pytest

# 3) Optional: enable live demos
cp .env.example .env          # PowerShell: Copy-Item .env.example .env
# edit .env and set OPENAI_API_KEY and/or ANTHROPIC_API_KEY
uv run python -m week_01_foundations.lab --live
```

A root launcher is included:

```bash
uv run python main.py                 # course overview
uv run python main.py --week 3        # interactive menu for Week 3
uv run python main.py --week 1 --offline
```

## What "interactive" means here

- **Offline first.** Each `--offline` path runs real SDK plumbing without network calls: OpenAI uses `agents.testing.ScriptedModel` through the actual `Runner` (tools, guardrails, approvals, sessions, typed output); Claude validates options, hooks, in-process MCP tool handlers, and approval callbacks directly. This makes the course usable without keys and suitable for CI.
- **Live when you choose.** `--live` and menu entries call the real providers, prompt for approvals where relevant, and print messages/tool calls/costs. Live demos require credentials; skipped providers are reported clearly.
- **Learn by changing.** Every week ends with exercises that extend the worked code and tests.
- **Checkpoint quizzes.** `--quiz` scores multiple-choice questions and explains each answer.

## Offline vs live coverage

| Capability | Offline proof | Needs credentials |
| --- | --- | --- |
| OpenAI agent loop, tools, handoffs, guardrails, approvals, `RunState`, `SQLiteSession`, typed output | Yes (`ScriptedModel`) | Model judgment/quality |
| OpenAI stdio MCP server discovery/call | Yes (real server + MCP client) | Live agent using MCP |
| Claude custom tools, hook callbacks, `can_use_tool`, option/schema wiring | Yes (direct handler/callback calls) | Actual CLI session |
| Claude built-in file tools, subagents, structured-output retries, cost/usage fields, OTel | Configuration/policy checks only | Yes |

**What tests cannot prove:** deterministic scripts do not show that a live model will pick the right tool, write a good summary, or follow instructions. The official migration cookbooks make the same distinction; use live evaluations for model behavior.

## Suggested 4-week schedule

| Week | Study + lab | Deliverable |
| --- | --- | --- |
| 1 | Read Week 1 README, run `--offline` then `--live`, complete exercises 1–2 | Working first agent in both SDKs; quiz passed |
| 2 | Orchestration patterns, shared MCP server, subagent restrictions | Extended triage/manager workflow + tests |
| 3 | Guardrails/approvals vs permissions/hooks; sessions; cost | Safe tool policy, approval flow, resume/session demo |
| 4 | Production checklist, testing strategy, capstone, rubric | Capstone running offline (and live if keys available), self-assessed with rubric, decision memo |

## Environment variables

| Variable | Used by | Notes |
| --- | --- | --- |
| `OPENAI_API_KEY` | OpenAI Agents SDK live paths | Never required for `--offline` or tests. |
| `TUTORIAL_OPENAI_MODEL` | OpenAI live paths | Optional explicit model override. Official docs recommend explicit model selection in production; leave unset to use the SDK default for portability. |
| `ANTHROPIC_API_KEY` | Claude Agent SDK live paths | The SDK also supports Bedrock, Claude Platform on AWS, Vertex/Agent Platform, Microsoft Foundry, and gateways. |
| `TUTORIAL_CLAUDE_MODEL` | Claude live paths | Optional explicit model override. Subagents in this course use the `"inherit"` alias. |

`.env` is loaded from the project root; real shell environment variables take precedence. `.env` is git-ignored.

## Versioning and maintenance notes

- `openai-agents` follows `0.Y.Z`: minor bumps can break non-beta public interfaces; a `v1.0.0-alpha.*` line exists separately. Check [release notes](https://openai.github.io/openai-agents-python/release/) / [CHANGELOG](https://github.com/openai/openai-agents-python/blob/main/CHANGELOG.md).
- `claude-agent-sdk` bundles a pinned Claude Code CLI; updating the SDK updates the CLI. Patch releases can include breaking changes; review the [Python CHANGELOG](https://github.com/anthropics/claude-agent-sdk-python/blob/main/CHANGELOG.md).
- Model names in docs and examples change faster than APIs. This course leaves live models unset by default and lets you pin them via `TUTORIAL_*_MODEL`.
- `mcp` Python SDK v2 renamed `FastMCP` to `MCPServer`; the shared server uses the current `mcp.server.mcpserver.MCPServer` API.

## Sources and deeper reading

- [`RESEARCH.md`](RESEARCH.md) — full research report: architecture, capability comparison, 2026 release highlights, migration mapping, decision guide, risks, and source list.
- [`week_02_orchestration/sample_app/`](week_02_orchestration/sample_app) and [`week_04_production_capstone/fixtures/`](week_04_production_capstone/fixtures) — fictional incident evidence used by the live and offline demos.
- Official starting points: [OpenAI Agents SDK docs](https://openai.github.io/openai-agents-python/) · [OpenAI Agents guide](https://developers.openai.com/api/docs/guides/agents/sdk) · [Claude Agent SDK docs](https://code.claude.com/docs/en/agent-sdk/overview) · [Claude Agent SDK Python reference](https://code.claude.com/docs/en/agent-sdk/python).
