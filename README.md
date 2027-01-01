# OpenAI Agents SDK × Claude Agent SDK — A 4-Week Interactive Tutorial

A hands-on, offline-first course comparing the two most prominent code-first agent SDKs. Each week is a self-contained tutorial folder with its own lesson, runnable lab, worked examples, and deterministic tests.

**Version snapshot:** verified against `openai-agents 0.30.0` and `claude-agent-sdk 0.2.205` (bundled Claude Code CLI `2.1.358`) on 2026-12-31. Both SDKs are pre-1.0 and change frequently; check the linked release notes before upgrading. The full comparison and source list live in [`RESEARCH.md`](RESEARCH.md).

## Quick setup

### Prerequisites

- **Python 3.14+** (`.python-version` pins the expected version).
- **[uv](https://docs.astral.sh/uv/)** for dependency and environment management.
- **Optional:** a funded `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, or `OPENROUTER_API_KEY` for `--live` demos. Offline labs and tests need no keys.

### 1. Install dependencies

```bash
uv sync
```

### 2. Run offline — no API keys needed

```bash
uv run python -m week_01_foundations.lab --offline
uv run python -m week_02_orchestration.lab --offline
uv run python -m week_03_control_memory.lab --offline
uv run python -m week_04_production_capstone.lab --offline
```

Run the deterministic test suite:

```bash
uv run pytest
```

### 3. Enable live demos (optional)

Copy the example environment file and add your keys:

```bash
cp .env.example .env          # PowerShell: Copy-Item .env.example .env
# Edit .env and set OPENAI_API_KEY, ANTHROPIC_API_KEY, and/or OPENROUTER_API_KEY
```

Then run a live lab:

```bash
uv run python -m week_01_foundations.lab --live
# or use the root launcher:
uv run python main.py --week 1 --live
```

`.env` is git-ignored and loaded from the project root. Shell environment variables take precedence over `.env`. Live paths require valid, funded provider credentials; see [Environment variables](#environment-variables) for optional model overrides.

### 4. Optional: route both SDKs through OpenRouter DeepSeek

This branch (`openrouter`) can simulate both providers with one OpenRouter key. When `OPENROUTER_API_KEY` is non-empty, it takes precedence over native provider credentials for live demos:

- **OpenAI Agents SDK** → OpenRouter's OpenAI-compatible Chat Completions API via `OpenAIChatCompletionsModel` (default model: `deepseek/deepseek-v4.1-flash-1214`).
- **Claude Agent SDK** → OpenRouter's Anthropic-compatible endpoint (`https://openrouter.ai/api`) via subprocess environment overrides: `ANTHROPIC_AUTH_TOKEN` carries the OpenRouter key, `ANTHROPIC_API_KEY` is explicitly empty, and Claude Code's role/subagent model variables are pinned to the same DeepSeek model.

```dotenv
OPENROUTER_API_KEY=sk-or-...
# Optional override for both SDKs:
# TUTORIAL_OPENROUTER_MODEL=deepseek/deepseek-v4.1-flash-1214
```

Then run any live lab normally:

```bash
uv run python -m week_01_foundations.lab --live
```

In OpenRouter mode, OpenAI-native trace export is disabled (inspect the OpenRouter Activity dashboard instead) and the native `TUTORIAL_OPENAI_MODEL` / `TUTORIAL_CLAUDE_MODEL` overrides are ignored. Claude Code is optimized for Anthropic models; OpenRouter warns that non-Anthropic routing may not support every Claude Code feature, so verify structured output, hooks, and subagents against the chosen model. Sources: [OpenRouter Anthropic Agent SDK guide](https://openrouter.ai/docs/guides/community/anthropic-agent-sdk) and [Claude Code integration guide](https://openrouter.ai/docs/cookbook/coding-agents/claude-code-integration).

## Browser UI (NiceGUI)

A local browser interface wraps the same four weekly labs:

```bash
uv run python -m webui.app
# open http://127.0.0.1:8080
```

The UI provides:
- An overview with provider status (OpenRouter DeepSeek, native credentials, or offline) and links to every week.
- Week pages with **Lab**, **Lesson**, and **Quiz** tabs.
- A **Lesson** tab that breaks every week into **5 study days × 8 hours = 40 hours per week** (20 days / 160 hours total), with outcomes, a timed eight-hour schedule, build tasks, lab anchor, checkpoints, deliverables, and official sources. The original week README stays available below as a collapsible lab reference.
- Streamed offline/live lab output in a console panel.
- Browser approval dialogs for live Week 3/4 `[y/N]` prompts.
- The full `RESEARCH.md` dossier at `/research`.

The server binds `127.0.0.1:8080` by default. Set `WEBUI_HOST` / `WEBUI_PORT` to change it, or `WEBUI_OPEN=1` to open a browser tab automatically. The UI is built with [NiceGUI 4.2](https://nicegui.io/) and reuses the existing lab modules and provider routing.

## Project structure

```text
openai-claude-framework-tutorial/
├── README.md                  # this file: setup, structure, and course map
├── RESEARCH.md                # deep comparison, citations, and design notes
├── main.py                    # root launcher for any week
├── pyproject.toml             # dependencies and pytest configuration
├── uv.lock                    # locked dependency versions
├── .env.example               # credential template (never commit real .env)
├── tests/
│   ├── test_openrouter.py     # OpenRouter routing and env isolation
│   └── test_webui.py          # web runner, prompt parsing, lesson plans, metadata
├── webui/
│   ├── app.py                 # NiceGUI pages: overview, weeks, daily lesson plan, quiz, lab runner
│   ├── course.py              # course metadata, README/lesson-plan/quiz loading, provider status
│   ├── runner.py              # streamed subprocess runner + approval prompt parsing
│   └── theme.py               # custom visual system and fonts
├── tutorial_kit/
│   ├── ui.py                  # menus, quiz runner, prompts, section formatting
│   ├── env.py                 # .env loading, credential checks, model overrides
│   ├── claude_io.py           # Claude message printer and query helper
│   ├── lesson_plan.py         # shared data model + validation for five-day study plans
│   └── mcp_runbooks.py        # shared stdio MCP server used in Week 2
├── week_01_foundations/
│   ├── README.md
│   ├── lesson_plan.py         # five days × 8 hours: outcomes, schedule, checkpoints, sources
│   ├── lab.py                 # interactive menu + --offline/--live/--quiz
│   ├── openai_basics.py
│   ├── claude_basics.py
│   ├── service_data.py
│   └── tests/test_week_01.py
├── week_02_orchestration/
│   ├── README.md
│   ├── lesson_plan.py         # five days × 8 hours: outcomes, schedule, checkpoints, sources
│   ├── lab.py
│   ├── openai_orchestration.py
│   ├── claude_orchestration.py
│   ├── sample_app/            # fictional runbook and service log fixtures
│   └── tests/test_week_02.py
├── week_03_control_memory/
│   ├── README.md
│   ├── lesson_plan.py         # five days × 8 hours: outcomes, schedule, checkpoints, sources
│   ├── lab.py
│   ├── openai_control.py
│   ├── claude_control.py
│   ├── workspace/             # scratch workspace for file-tool demos
│   └── tests/test_week_03.py
└── week_04_production_capstone/
    ├── README.md
    ├── lesson_plan.py         # five days × 8 hours: outcomes, schedule, checkpoints, sources
    ├── lab.py
    ├── domain.py              # shared incident model and rubric helpers
    ├── openai_capstone.py
    ├── claude_capstone.py
    ├── fixtures/              # capstone incident evidence
    └── tests/test_week_04.py
```

## Week structure

Every week lives in its own folder and follows the same layout:

- **`README.md`** — learning objectives, concept briefing with official sources, guided walkthrough, exercises, and checkpoint answers.
- **`lesson_plan.py`** — the web UI's five-day, 40-hour study plan: each day has outcomes, a timed 8-hour schedule, build tasks, a checkpoint, a deliverable, and official sources.
- **`lab.py`** — the weekly lab. Running it without flags opens an interactive menu; it also supports `--offline`, `--live`, and `--quiz` modes.
- **Worked examples** — one or more modules showing the OpenAI and Claude implementations side by side, plus shared domain data.
- **`tests/`** — offline tests covering that week's mechanics and policy logic without requiring API calls.
- **Assets** — fixtures or a scratch workspace where a week needs sample data or file-tool targets.

### Week-by-week syllabus

| Week | Theme | What you learn and build | Deliverable | Run |
| --- | --- | --- | --- | --- |
| 1 | Foundations | First agent in each SDK; agent loops; function tools vs in-process MCP tools; structured output | Working first agent in both SDKs; quiz passed | `uv run python -m week_01_foundations.lab` |
| 2 | Tools, MCP & orchestration | OpenAI handoffs and agents-as-tools; shared stdio MCP server; Claude subagents and restricted tool policies | Extended triage/manager workflow with tests | `uv run python -m week_02_orchestration.lab` |
| 3 | Control, safety & memory | Guardrails; approvals/HITL and resumable `RunState`; Claude permissions and hooks; sessions; cost and usage | Safe tool policy, approval flow, resume/session demo | `uv run python -m week_03_control_memory.lab` |
| 4 | Production & capstone | Observability and tracing; testing strategy; production checklist; incident-review capstone in both SDKs; decision rubric | Capstone running offline (and live with keys), self-assessed with rubric, decision memo | `uv run python -m week_04_production_capstone.lab` |

Suggested pace: one week per calendar week, studied as five days of eight hours each (40 hours/week, 160 hours total). Use the web UI's Lesson tab day by day, run each week's offline lab first, then the live path if credentials are available, complete the exercises, and finish with `--quiz`.

## Running the labs

A root launcher is included:

```bash
uv run python main.py                 # course overview
uv run python main.py --week 3        # interactive menu for Week 3
uv run python main.py --week 1 --offline
```

Or launch the browser UI:

```bash
uv run python -m webui.app
```

Each week's `lab.py` accepts:

| Flag | Behavior |
| --- | --- |
| *(no flag)* | Interactive menu of offline demos, live demos, comparison, and quiz. |
| `--offline` | Runs all offline demos for that week without network calls. |
| `--live` | Runs the live provider paths (requires credentials and funded accounts). |
| `--quiz` | Scores the checkpoint quiz and explains each answer. |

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

## Environment variables

| Variable | Used by | Notes |
| --- | --- | --- |
| `OPENAI_API_KEY` | OpenAI Agents SDK live paths | Never required for `--offline` or tests. Ignored when `OPENROUTER_API_KEY` is set. |
| `TUTORIAL_OPENAI_MODEL` | OpenAI live paths | Optional explicit model override. Official docs recommend explicit model selection in production; leave unset to use the SDK default for portability. Ignored in OpenRouter mode. |
| `ANTHROPIC_API_KEY` | Claude Agent SDK live paths | The SDK also supports Bedrock, Claude Platform on AWS, Vertex/Agent Platform, Microsoft Foundry, and gateways. Ignored when `OPENROUTER_API_KEY` is set. |
| `TUTORIAL_CLAUDE_MODEL` | Claude live paths | Optional explicit model override. Subagents in this course use the `"inherit"` alias. Ignored in OpenRouter mode. |
| `OPENROUTER_API_KEY` | Both SDKs' live paths (`openrouter` branch) | When non-empty, routes both SDKs through OpenRouter DeepSeek and takes precedence over native provider credentials. Offline labs and tests still need no key. |
| `TUTORIAL_OPENROUTER_MODEL` | OpenRouter live paths | Optional model override for both SDKs; default `deepseek/deepseek-v4.1-flash-1214`. |

## Versioning and maintenance notes

- `openai-agents` follows `0.Y.Z`: minor bumps can break non-beta public interfaces; a `v1.0.0-alpha.*` line exists separately. Check [release notes](https://openai.github.io/openai-agents-python/release/) / [CHANGELOG](https://github.com/openai/openai-agents-python/blob/main/CHANGELOG.md).
- `claude-agent-sdk` bundles a pinned Claude Code CLI; updating the SDK updates the CLI. Patch releases can include breaking changes; review the [Python CHANGELOG](https://github.com/anthropics/claude-agent-sdk-python/blob/main/CHANGELOG.md).
- Model names in docs and examples change faster than APIs. This course leaves live models unset by default and lets you pin them via `TUTORIAL_*_MODEL`.
- `mcp` Python SDK v2 renamed `FastMCP` to `MCPServer`; the shared server uses the current `mcp.server.mcpserver.MCPServer` API.

## Sources and deeper reading

- [`RESEARCH.md`](RESEARCH.md) — full research report: architecture, capability comparison, 2026 release highlights, migration mapping, decision guide, risks, and source list.
- [`week_02_orchestration/sample_app/`](week_02_orchestration/sample_app) and [`week_04_production_capstone/fixtures/`](week_04_production_capstone/fixtures) — fictional incident evidence used by the live and offline demos.
- Official starting points: [OpenAI Agents SDK docs](https://openai.github.io/openai-agents-python/) · [OpenAI Agents guide](https://developers.openai.com/api/docs/guides/agents/sdk) · [Claude Agent SDK docs](https://code.claude.com/docs/en/agent-sdk/overview) · [Claude Agent SDK Python reference](https://code.claude.com/docs/en/agent-sdk/python).
