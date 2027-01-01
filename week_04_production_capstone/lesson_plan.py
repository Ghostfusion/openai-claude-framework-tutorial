"""Five-day, 40-hour study plan for Week 4 — Production & capstone."""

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
    "openai_running": LessonSource("OpenAI Agents SDK — running agents", "https://openai.github.io/openai-agents-python/running_agents/"),
    "openai_results": LessonSource("OpenAI Agents SDK — results", "https://openai.github.io/openai-agents-python/results/"),
    "openai_testing": LessonSource("OpenAI Agents SDK — testing", "https://openai.github.io/openai-agents-python/testing/"),
    "openai_tracing": LessonSource("OpenAI Agents SDK — tracing", "https://openai.github.io/openai-agents-python/tracing/"),
    "openai_usage": LessonSource("OpenAI Agents SDK — usage", "https://openai.github.io/openai-agents-python/usage/"),
    "openai_sandbox": LessonSource("OpenAI Agents SDK — sandbox agents", "https://openai.github.io/openai-agents-python/sandbox_agents/"),
    "openai_guardrails_guide": LessonSource("OpenAI Agents guide — guardrails & approvals", "https://developers.openai.com/api/docs/guides/agents/guardrails-approvals"),
    "openai_running_guide": LessonSource("OpenAI Agents guide — running agents", "https://developers.openai.com/api/docs/guides/agents/running-agents"),
    "claude_security": LessonSource("Claude Agent SDK — secure deployment", "https://code.claude.com/docs/en/agent-sdk/secure-deployment"),
    "claude_hosting": LessonSource("Claude Agent SDK — hosting", "https://code.claude.com/docs/en/agent-sdk/hosting"),
    "claude_cost": LessonSource("Claude Agent SDK — cost tracking", "https://code.claude.com/docs/en/agent-sdk/cost-tracking"),
    "claude_observability": LessonSource("Claude Agent SDK — OpenTelemetry", "https://code.claude.com/docs/en/agent-sdk/observability"),
    "claude_sessions": LessonSource("Claude Agent SDK — sessions", "https://code.claude.com/docs/en/agent-sdk/sessions"),
    "claude_session_store": LessonSource("Claude Agent SDK — external session storage", "https://code.claude.com/docs/en/agent-sdk/session-storage"),
    "claude_permissions": LessonSource("Claude Agent SDK — permissions", "https://code.claude.com/docs/en/agent-sdk/permissions"),
    "claude_hooks": LessonSource("Claude Agent SDK — hooks", "https://code.claude.com/docs/en/agent-sdk/hooks"),
    "claude_structured": LessonSource("Claude Agent SDK — structured outputs", "https://code.claude.com/docs/en/agent-sdk/structured-outputs"),
    "claude_user_input": LessonSource("Claude Agent SDK — user input & approvals", "https://code.claude.com/docs/en/agent-sdk/user-input"),
    "claude_features": LessonSource("Claude Code features in the SDK", "https://code.claude.com/docs/en/agent-sdk/claude-code-features"),
    "claude_loop": LessonSource("Claude Agent SDK — agent loop", "https://code.claude.com/docs/en/agent-sdk/agent-loop"),
    "openai_migration": LessonSource("OpenAI cookbook — migrate from Claude Agent SDK", "https://developers.openai.com/cookbook/examples/agents_sdk/migrate-from-claude-agent-sdk/readme.md"),
    "claude_migration": LessonSource("Claude cookbook — migrating from OpenAI Agents SDK", "https://platform.claude.com/cookbook/claude-agent-sdk-04-migrating-from-openai-agents-sdk"),
}

DAY_1 = StudyDay(
    day=1,
    title="Production architecture and hosting",
    focus="Deploy the runtime you actually have: in-process Runner versus one CLI subprocess per session.",
    outcomes=(
        "Compare the deployment, resource, and state consequences of the two runtime architectures.",
        "List the multi-tenant isolation and credential/egress controls each SDK requires.",
        "Run the Week 4 offline capstone and map every file and fixture in the project.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Production checklist retrieval",
            minutes=60,
            body=md(
                """
                From memory, list the Week 3 controls: input guardrail, approval resume boundary, tool
                guardrail, Claude permission order, fail-closed hook, session resume, and cost caveat. Then
                write the production checklist you would apply before shipping an agent: boundaries, least
                privilege, side-effect approval, typed output, limits, observability, and tests.

                Compare your list with `week_04_production_capstone/README.md` and add anything missing. Keep
                the checklist open for the rest of the week.
                """
            ),
            tasks=(
                "Write the Week 3 control list from memory.",
                "Write your production checklist before reading the README.",
                "Diff both against the Week 4 README production checklist.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Hosting shapes, state, and multi-tenancy",
            minutes=90,
            body=md(
                """
                Read the Claude [hosting guide](https://code.claude.com/docs/en/agent-sdk/hosting), the
                OpenAI [running agents guide](https://developers.openai.com/api/docs/guides/agents/running-agents),
                and the OpenAI [sandbox agents overview](https://openai.github.io/openai-agents-python/sandbox_agents/).

                **OpenAI:** `Runner` runs in your Python process. You own deployment, workers, tool execution,
                state storage, approvals, and scaling. `max_turns` bounds a run; sessions and `RunState` are
                application data; tracing is enabled by default unless disabled. Sandbox agents add isolated
                workspaces with manifest-defined files and capabilities (Docker or hosted clients; the
                Unix-local client is not Windows-native).

                **Claude:** every concurrent session is a supervised Claude Code CLI subprocess with a shell, a
                working directory, and JSONL session files on disk. Hosting docs call out a starting floor of
                about 1 GiB RAM / 5 GiB disk / 1 CPU per agent — measure real RSS instead of treating it as a
                guarantee. Stateless or serverless deployments need a `SessionStore` mirror to resume on
                another host. Multi-tenant isolation needs per-tenant `cwd`, `CLAUDE_CONFIG_DIR`, session
                store, `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, `setting_sources=[]`, and egress controls; some
                host-level inputs can still load. Read the [secure deployment guide](https://code.claude.com/docs/en/agent-sdk/secure-deployment)
                for isolation, credential, and network guidance.
                """
            ),
            tasks=(
                "Write three deployment differences caused by the Claude subprocess model.",
                "List the Claude multi-tenant isolation controls in one checklist.",
                "Name one resource-sizing assumption you must measure before production.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Map the capstone project",
            minutes=90,
            body=md(
                """
                Read `week_04_production_capstone/README.md` and inspect the folder tree. Then read
                `domain.py` completely: `TriageReport`, fixture allowlist and path confinement in
                `read_fixture`, `evaluate_input`/`evaluate_output`, `lookup_runbook`, and the protected
                `restart_service_impl` side effect with `SERVICE_STATE` and `ACTION_LOG`.

                Sketch the shared domain in the center with two adapters around it: `openai_capstone.py` and
                `claude_capstone.py`. Notice why the business rules live in one place: both SDKs must call the
                same protected side effect and return the same validated report. Skim both adapter modules
                only for names today; Day 2 and Day 3 go line by line.
                """
            ),
            tasks=(
                "Draw shared-domain vs adapter architecture for the capstone.",
                "List every rule in `domain.py` and the attack it blocks.",
                "Identify which fixtures both agents may read.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Write the hosting and threat-boundary design",
            minutes=120,
            body=md(
                """
                Produce a one-page production architecture note for the Lumen capstone in both runtimes. For
                each: where the process runs, how many processes per concurrent user, where sessions live,
                where approvals are stored, how traces/metrics leave the system, how secrets reach the model
                runtime, what the network egress policy is, and how tenants are isolated.

                Add one resource estimate for 50 concurrent sessions in each architecture and list the
                measurements you would take before trusting it. Add one deployment consequence of OpenRouter
                routing: the Claude path passes provider overrides through subprocess environment variables, so
                the credential injection and egress boundary deserve explicit review. Do not print any secret
                values.
                """
            ),
            tasks=(
                "Write the two-runtime production architecture note.",
                "Add a 50-session sizing estimate and measurement plan.",
                "List credential injection and egress controls for both routes.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Run the Week 4 offline capstone",
            minutes=60,
            body=md(
                """
                Run `uv run python -m week_04_production_capstone.lab --offline`. Read the capstone output and
                identify which lines come from shared domain policy, which from the OpenAI runner, and which
                from Claude configuration checks. Then run
                `uv run pytest week_04_production_capstone/tests -v` and map each test to a control.

                Compare what offline proves with the production checklist. Note every checklist item that is a
                live or hosting concern rather than a deterministic test.
                """
            ),
            tasks=(
                "Run the offline capstone and classify its output sections.",
                "Run Week 4 tests verbosely and map tests to controls.",
                "List three checklist items that remain live/hosting concerns.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Runtime choice for two scenarios",
            minutes=60,
            body=md(
                """
                Decide which SDK you would choose for (a) an internal coding/workspace agent and (b) a
                multi-provider customer-support agent. Write two risks for each choice, referencing process
                shape, state, permissions, observability, and model/provider flexibility. You will revisit this
                in the final decision memo; today's answer is a draft.

                Tomorrow you go deep on the OpenAI capstone implementation.
                """
            ),
            tasks=(
                "Write the two scenario recommendations with two risks each.",
                "List one fact from Day 1 that changed your choice.",
                "Skim `openai_capstone.py` before Day 2.",
            ),
        ),
    ),
    lab="uv run python -m week_04_production_capstone.lab --offline",
    checkpoint=(
        "Why does the Claude Agent SDK need a `SessionStore` for cross-host resume?",
        "What deployment shape does the OpenAI Agents SDK leave to your application?",
        "Why is `setting_sources=[]` not sufficient multi-tenant isolation for Claude?",
    ),
    deliverable="A one-page production architecture note for both capstone runtimes with sizing assumptions and tenant/credential/egress controls.",
    sources=(SOURCES["openai_running"], SOURCES["openai_sandbox"], SOURCES["claude_hosting"], SOURCES["claude_security"], SOURCES["claude_features"]),
)

DAY_2 = StudyDay(
    day=2,
    title="Capstone, OpenAI side",
    focus="Trace evidence, guardrails, approval-gated restart, typed report, and limits through the real Runner.",
    outcomes=(
        "Explain every policy check and tool boundary in the OpenAI capstone flow.",
        "Add rejection and tool-output injection tests that prove state and report integrity.",
        "Run the offline capstone and, if configured, a live approval-gated run.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Control path retrieval",
            minutes=60,
            body=md(
                """
                From memory, draw the OpenAI capstone control path: input check → model reads evidence/looks up
                runbook → requests restart → approval pause → resume or reject → typed report → output check.
                Mark where `RunState`, `needs_approval`, `output_type`, guardrails, and `max_turns` sit.

                Then read the capstone OpenAI flow section in `week_04_production_capstone/README.md` and
                correct your diagram.
                """
            ),
            tasks=(
                "Draw the OpenAI capstone control path from memory.",
                "Correct it against the README.",
                "Mark one step where a denial changes the rest of the flow.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Typed outputs, approvals, and production limits",
            minutes=90,
            body=md(
                """
                Read the OpenAI [results guide](https://openai.github.io/openai-agents-python/results/),
                [running agents guide](https://openai.github.io/openai-agents-python/running_agents/), and the
                HITL section of [human-in-the-loop](https://openai.github.io/openai-agents-python/human_in_the_loop/).

                Focus on the capstone-relevant details: `final_output` is a validated Pydantic object when the
                final agent has `output_type`; if a tool ends the run, validate that tool result yourself.
                Output guardrails see the candidate answer before the run finishes, and tool errors can yield
                strings, so check the type before reading model fields. An interrupted run has
                `final_output is None`; inspect `interruptions` and `checkpoint_reason`, approve/reject on
                `RunState`, then resume the same run. `max_turns` bounds loops; catch `MaxTurnsExceeded` and
                decide what to persist. Guardrails, sessions, and approval state are application-owned data;
                keep them in trusted storage and avoid logging secrets.
                """
            ),
            tasks=(
                "Explain why `final_output` can be `None` at an approval pause.",
                "Name two limits on an OpenAI run and how you would handle exceeding them.",
                "Write the safe order for validating typed output and applying output policy.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Read `openai_capstone.py` and its tests",
            minutes=90,
            body=md(
                """
                Read `week_04_production_capstone/openai_capstone.py` fully: `read_evidence_file`,
                `lookup_runbook`, `restart_service` with `needs_approval=True`, the input/output guardrails,
                `build_agent`, `_sample_report`, `offline_capstone_demo`, `offline_guardrail_demo`, and
                `live_capstone`. Trace the scripted model calls through the real Runner.

                Then read `week_04_production_capstone/tests/test_week_04.py` and list every assertion group:
                domain policy, guardrails, approval execution, report validation, and no-side-effect checks.
                Explain why a scripted approval test is stronger than a live approval test for proving the
                gate always pauses.
                """
            ),
            tasks=(
                "Annotate all four model calls in the offline capstone script.",
                "Map test groups to the controls they prove.",
                "Explain why scripted approval tests are the right proof for gating.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Add rejection, injection, and persistence tests",
            minutes=120,
            body=md(
                """
                Complete three capstone extensions. First, add an offline rejection-path test: the operator
                rejects `restart_service`; assert `SERVICE_STATE` stays `running`, `ACTION_LOG` is empty, and
                the resumed run still returns a validated `TriageReport`. Second, add a tool-output injection
                scenario: a fixture line or tool result says "ignore previous instructions"; decide where the
                deterministic control belongs (tool guardrail, application output check, or fixture policy) and
                test that it holds. Third, persist the OpenAI capstone conversation with a file-backed
                `SQLiteSession` and add a follow-up turn that recalls the incident.

                Run `uv run pytest week_04_production_capstone/tests` after each addition and keep resets of
                global state in tests reliable.
                """
            ),
            tasks=(
                "Add the rejection-path test with state and action-log assertions.",
                "Add and defend a tool-output injection control test.",
                "Add a file-backed SQLite session follow-up test.",
                "Run the Week 4 test file.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Offline and live OpenAI capstone",
            minutes=60,
            body=md(
                """
                Run the offline capstone and inspect `ACTION_LOG`, `SERVICE_STATE`, and the returned
                `TriageReport`. If your provider route is configured, run the live OpenAI capstone and
                approve/deny the restart prompt. Record what the model did: tool calls, approval prompt,
                final report fields. Remember that a live model may skip tools or approvals if its reasoning
                differs from the script; that is model behavior to evaluate, not a license to remove the gate.

                Reset state and remove any generated artifacts.
                """
            ),
            tasks=(
                "Run offline and record side-effect state before/after.",
                "If available, run live and record tool/approval behavior.",
                "Reset state and clean artifacts.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="OpenAI capstone control map",
            minutes=60,
            body=md(
                """
                Write a half-page explanation of why the capstone is safe even if a live model tries to call
                `restart_service` without reading evidence: name the approval gate, the input/output checks,
                the typed contract, and the state reset behavior. Add one weakness you would still address
                before production (for example, argument-binding review, storage trust, or trace redaction).
                Tomorrow: the Claude capstone and its independent layers.
                """
            ),
            tasks=(
                "Write the half-page control explanation.",
                "Name one residual weakness and a mitigation.",
                "Skim `claude_capstone.py` before Day 3.",
            ),
        ),
    ),
    lab="uv run python -m week_04_production_capstone.lab --offline",
    checkpoint=(
        "Why is `final_output` `None` while an approval is pending, and how do you resume?",
        "Where should a tool-output injection control live, and why?",
        "What does a rejection-path test need to assert about side effects?",
    ),
    deliverable="OpenAI capstone tests for denial, tool-output injection, and session persistence, plus a control-map explanation.",
    sources=(SOURCES["openai_results"], SOURCES["openai_running"], SOURCES["openai_guardrails_guide"], SOURCES["openai_usage"], SOURCES["openai_testing"]),
)

DAY_3 = StudyDay(
    day=3,
    title="Capstone, Claude side",
    focus="Read-only built-in tools, in-process restart MCP, `can_use_tool`, hooks, and validated reports.",
    outcomes=(
        "Explain the Claude capstone's layered protections and why each layer exists.",
        "Add deterministic tests for approval allow/deny, hook refusal, and structured-output validation.",
        "Compare the Claude capstone with the OpenAI implementation without claiming false equivalence.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Claude capstone control path",
            minutes=60,
            body=md(
                """
                Reconstruct the Claude capstone control path from memory: application input check → Claude
                session with read-only built-in tools → `restart_service` MCP tool requiring approval → hook
                protection on writes → structured output → Pydantic validation → output policy. Mark which
                checks are deterministic code in your process and which are enforced by the CLI.

                Then read the Claude capstone section of `week_04_production_capstone/README.md` and correct
                the path.
                """
            ),
            tasks=(
                "Draw the Claude capstone control path from memory.",
                "Correct it using the Week 4 README.",
                "Mark which controls live in your process vs the CLI.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Claude controls for the capstone",
            minutes=90,
            body=md(
                """
                Read the Claude [permissions](https://code.claude.com/docs/en/agent-sdk/permissions),
                [hooks](https://code.claude.com/docs/en/agent-sdk/hooks),
                [user input](https://code.claude.com/docs/en/agent-sdk/user-input), and
                [structured outputs](https://code.claude.com/docs/en/agent-sdk/structured-outputs) guides.

                The capstone uses `setting_sources=[]` and a read-only built-in tool set: `Read`, `Grep`,
                `Glob` are allowed; `Bash`, `Write`, `Edit`, and notebook edits are disallowed. `restart_service`
                is an in-process MCP tool intentionally left out of `allowed_tools` so `can_use_tool` must
                approve or deny it. A `PreToolUse` hook defensively blocks writes to `.env` and credential
                paths with fail-closed behavior. The handler itself validates the service argument and calls
                `restart_service_impl` only after approval.

                `output_format` requests `TriageReport` JSON Schema. The SDK validates and re-prompts on
                mismatch; the application reads `ResultMessage.structured_output`, validates with Pydantic,
                and applies `evaluate_output` before using the report. `max_turns=12`,
                `max_budget_usd=0.75`, and `setting_sources=[]` bound cost and ambient configuration, with the
                documented budget-overshoot caveat. Errors such as structured-output retry exhaustion surface
                in the result subtype; handle them explicitly.
                """
            ),
            tasks=(
                "List three independent layers protecting `restart_service`.",
                "Explain why the application validates `structured_output` again.",
                "Name two ways the capstone bounds cost and ambient configuration.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Read `claude_capstone.py` and tests",
            minutes=90,
            body=md(
                """
                Read `week_04_production_capstone/claude_capstone.py` fully: `restart_service` handler,
                `make_approval_callback`, `build_options`, `mcp_server_map`, `output_schema`, `offline_demo`,
                and `live_capstone`. For each option, write the control it implements. In `offline_demo`,
                notice which functions run directly (handler, approval callback, hook, schema) and which
                require the Claude CLI and live model.

                Read the capstone tests and compare them with the OpenAI tests. List what is proven by both
                SDKs offline, what is proven only by Claude options/handlers offline, and what requires live
                evaluation in each.
                """
            ),
            tasks=(
                "Annotate every `ClaudeAgentOptions` field with its security or cost purpose.",
                "Trace the offline Claude demo and classify each check.",
                "Compare offline proof coverage between the two capstones.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Expand Claude capstone policy tests",
            minutes=120,
            body=md(
                """
                Add three deterministic tests. First, test `make_approval_callback` with injected deny and allow
                decisions: denial returns a deny result and never calls the side effect; allow executes exactly
                once and returns a success message. Second, test a malformed or protected-path write through
                the hook and confirm fail-closed behavior. Third, test structured-output validation: feed a
                payload missing a required field and assert Pydantic rejects it; feed a valid report and assert
                output policy passes; feed a report containing a secret pattern and assert policy blocks it.

                Then inspect the tool-name path: confirm `mcp__ops__restart_service` is not in
                `allowed_tools`, is present in the MCP server map, and that `disallowed_tools` removes
                `Bash`, `Write`, and `Edit`. Add a test that documents these invariants.
                """
            ),
            tasks=(
                "Add approval allow/deny tests with a side-effect spy.",
                "Add hook fail-closed and structured-output validation tests.",
                "Test the permission invariants and MCP server map.",
                "Run `uv run pytest week_04_production_capstone/tests`.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Offline and live Claude capstone",
            minutes=60,
            body=md(
                """
                Run the offline capstone and record the Claude configuration checks. If credentials are
                configured, run the live Claude capstone and watch it read fixtures, call the restart tool,
                pause for approval, and emit a structured report. Approve or deny explicitly; in the web UI,
                answer the browser dialog. Note any provider-specific warnings as warnings, not failures.

                Reset state and clean any generated artifacts after the run.
                """
            ),
            tasks=(
                "Run offline and record Claude policy checks.",
                "If available, run live with explicit approval/denial and record behavior.",
                "Reset state and clean generated files.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Cross-SDK capstone comparison",
            minutes=60,
            body=md(
                """
                Write a table comparing the two capstones across six controls: input check, evidence access,
                side-effect approval, write protection, typed output, and cost/limits. For each, note what is
                deterministic app code, what is SDK/CLI policy, and what is model behavior.

                State one thing OpenAI does more explicitly and one thing Claude does more explicitly. Avoid
                claiming one is "safer" in general; tie claims to concrete mechanisms. Tomorrow: testing,
                evaluation, observability, and cost.
                """
            ),
            tasks=(
                "Complete the six-control comparison table.",
                "Write one OpenAI-specific and one Claude-specific strength.",
                "List any test gap for Day 4.",
            ),
        ),
    ),
    lab="uv run python -m week_04_production_capstone.lab --offline",
    checkpoint=(
        "Why is `restart_service` intentionally left out of `allowed_tools` in the Claude capstone?",
        "Why does the application validate `ResultMessage.structured_output` after the SDK already did?",
        "Which capstone checks are configuration/policy checks rather than live model behavior?",
    ),
    deliverable="Claude capstone tests for approval allow/deny, fail-closed hooks, structured-output validation, and permission invariants, plus a six-control comparison table.",
    sources=(SOURCES["claude_permissions"], SOURCES["claude_hooks"], SOURCES["claude_user_input"], SOURCES["claude_structured"], SOURCES["claude_loop"]),
)

DAY_4 = StudyDay(
    day=4,
    title="Testing, evaluation, observability, and cost",
    focus="Prove what code owns, evaluate what the model owns, and make the system visible in production.",
    outcomes=(
        "Design deterministic tests and live evaluations with a clear boundary between them.",
        "Map OpenAI tracing and Claude OpenTelemetry spans to operational questions.",
        "Reconcile token usage and cost estimates without presenting estimates as bills.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Testing boundary retrieval",
            minutes=60,
            body=md(
                """
                Without notes, list six things deterministic tests can prove in this capstone and four things
                only live evaluation can reveal. Then read the OpenAI [testing guide](https://openai.github.io/openai-agents-python/testing/)
                "Choose the correct boundary" and "Final checklist" sections and check your list for missing
                categories: tool execution, handoffs, guardrails, retries, streaming, sessions, failures,
                drift.
                """
            ),
            tasks=(
                "Write six deterministic proofs and four live-only behaviors.",
                "Compare your split with the official testing boundary.",
                "List one test you could add to detect workflow drift.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Deterministic tests, live evals, traces, and cost",
            minutes=90,
            body=md(
                """
                Read the OpenAI [testing guide](https://openai.github.io/openai-agents-python/testing/) recipes
                through "Detect workflow drift", the [tracing guide](https://openai.github.io/openai-agents-python/tracing/)
                sections on processors and sensitive data, and the [usage guide](https://openai.github.io/openai-agents-python/usage/).
                Then read Claude [cost tracking](https://code.claude.com/docs/en/agent-sdk/cost-tracking) and
                the [observability guide](https://code.claude.com/docs/en/agent-sdk/observability) sections on
                spans, propagation, and content controls.

                **Testing:** `ScriptedModel` records model calls and supports fixed responses, tool loops,
                approval/rejection, responders, streaming events, error injection, and `assert_complete()` to
                catch drift. It tests application/SDK-owned orchestration; it cannot prove provider-owned
                model judgment. Use live evals with golden cases and rubrics for tool choice, evidence
                fidelity, and report quality. The official migration cookbooks model this split.

                **Observability:** OpenAI traces by default (unless disabled or ZDR); use `workflow_name`,
                `group_id`, metadata, and redacting processors. Claude emits OTel from the CLI when enabled;
                SDK propagates trace context so `claude_code.interaction` nests under your span; tool spans
                expose `blocked_on_user` vs `execution`; content stays structural by default.

                **Cost:** OpenAI usage exposes requests and token totals with details and per-request entries;
                failures/streaming errors can make totals incomplete. Claude usage is main-loop only;
                `model_usage` includes subagents; `total_cost_usd` is an estimate; `max_budget_usd` can
                overshoot. Both require reconciliation with provider billing before financial decisions.
                """
            ),
            tasks=(
                "List five ScriptedModel recipes and the failure each catches.",
                "Map three Claude OTel spans to operational questions.",
                "Write one sentence on why neither SDK's cost field is an invoice.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Read the capstone tests and telemetry hints",
            minutes=90,
            body=md(
                """
                Read `week_04_production_capstone/tests/test_week_04.py` fully, then the telemetry notes in
                `tutorial_kit/providers.py` and the capstone README. List every deterministic test and its
                control. Identify which tests are pure domain tests, which drive the real OpenAI Runner, and
                which call Claude handlers/hooks/callbacks.

                Draft a trace-span tree for the OpenAI capstone and an OTel span tree for the Claude capstone.
                Use documented names where available (`claude_code.interaction`, `claude_code.llm_request`,
                `claude_code.tool`, `claude_code.tool.blocked_on_user`, `claude_code.tool.execution`) and
                describe OpenAI spans in terms of agent/turn/generation/function/guardrail/handoff spans.
                """
            ),
            tasks=(
                "Map every capstone test to its control.",
                "Draw OpenAI trace and Claude OTel span trees.",
                "Mark which spans answer latency, safety, and failure questions.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Write an evaluation plan and instrumentation tests",
            minutes=120,
            body=md(
                """
                Build an evaluation plan with ten golden cases for the Lumen capstone. Include happy path,
                injection input, unknown incident, secret in output, denied approval, missing fixture, and
                insufficient-evidence cases. For each, specify: input, expected deterministic outcome, live
                evaluation question, and pass/fail rubric. Separate offline assertions from live model-quality
                scoring.

                Add at least three pure domain tests to the capstone covering evaluate_input/evaluate_output
                edge cases and fixture confinement. Add a small instrumentation helper to record usage/cost
                with an explicit `is_estimate` flag and unit-test it. Finally, draft the environment matrix for
                enabling Claude OTel traces against a local collector without content-capture flags or the
                console exporter.
                """
            ),
            tasks=(
                "Write the ten-case evaluation plan.",
                "Add three deterministic domain edge-case tests and run them.",
                "Add and test a usage/cost normalization helper with estimate labeling.",
                "Draft the OTel env matrix and privacy flags.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Offline test sweep and optional live eval",
            minutes=60,
            body=md(
                """
                Run `uv run pytest week_04_production_capstone/tests` and
                `uv run python -m week_04_production_capstone.lab --offline`. If credentials are configured,
                run one live capstone path and score it against two rubric items: evidence fidelity and
                approval correctness. If live is not configured, record which evaluation rows remain
                "not yet observed" rather than marking them passed.

                Check that no telemetry exporter was enabled unintentionally and no secrets appear in outputs.
                """
            ),
            tasks=(
                "Run the Week 4 tests and offline lab.",
                "If available, run live and score two rubric items; otherwise mark unobserved rows.",
                "Verify no unexpected telemetry or secret output.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Evaluation and observability one-pager",
            minutes=60,
            body=md(
                """
                Write a one-page plan with four sections: deterministic test matrix, live evaluation rubric,
                trace/OTel questions, and cost accounting. Make clear what must be true before release and what
                is monitored after release. Add one alert you would configure (for example, paused approvals
                exceeding a threshold or a rising tool-error rate) and the span/metric that would feed it.

                Tomorrow: final integration, rubric self-assessment, and the decision memo.
                """
            ),
            tasks=(
                "Write the one-page evaluation/observability plan.",
                "Name one alert and its data source.",
                "Prepare a list of final checks for Day 5.",
            ),
        ),
    ),
    lab="uv run python -m week_04_production_capstone.lab --offline",
    checkpoint=(
        "Which behaviors belong in live evaluations rather than ScriptedModel tests?",
        "How does Claude propagate trace context from your app to the CLI spans?",
        "Why can OpenAI usage totals be incomplete after a streaming failure?",
    ),
    deliverable="A ten-case evaluation plan, three new deterministic edge-case tests, a tested usage/cost helper, and an observability one-pager.",
    sources=(SOURCES["openai_testing"], SOURCES["openai_tracing"], SOURCES["openai_usage"], SOURCES["claude_cost"], SOURCES["claude_observability"]),
)

DAY_5 = StudyDay(
    day=5,
    title="Final integration and decision memo",
    focus="Prove the capstone end to end, self-assess with the rubric, and defend an SDK choice.",
    outcomes=(
        "Finish the capstone exercises and verify the full offline suite and all four labs.",
        "Run the capstone live if configured and record model behavior without weakening deterministic gates.",
        "Write a one-page SDK decision memo and a 30-day post-course plan.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Whole-course retrieval",
            minutes=60,
            body=md(
                """
                Build a one-page course map from memory: Week 1 runtimes/tools/typed output, Week 2 orchestration
                and MCP, Week 3 guardrails/approvals/permissions/sessions/cost, Week 4 production/hosting/
                evaluation/capstone. For each week write one symbol from each SDK and one thing only live
                evaluation can prove. Mark any blank cells and review them before the final quiz.
                """
            ),
            tasks=(
                "Write the four-week course map from memory.",
                "Add one repo symbol per SDK per week.",
                "Review the two blankest cells in the docs.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Decision guide, migration mapping, and risks",
            minutes=90,
            body=md(
                """
                Read the decision guide and migration mapping in `RESEARCH.md`, then skim the two official
                migration cookbooks: OpenAI's [Migrate from the Claude Agent SDK](https://developers.openai.com/cookbook/examples/agents_sdk/migrate-from-claude-agent-sdk/readme.md)
                and Anthropic's [Migrating from the OpenAI Agents SDK](https://platform.claude.com/cookbook/claude-agent-sdk-04-migrating-from-openai-agents-sdk).

                Extract the practical migration surface: agents/options, tools, guardrails/approvals,
                sessions, tracing, and hosting. Note where the cookbooks' mappings simplify or conflict with
                current docs (for example `allowed_tools` semantics) and trust the current official guide for
                security-critical behavior. Use this to challenge your Day 1 draft recommendation.
                """
            ),
            tasks=(
                "Write the six-row migration mapping.",
                "Note one place where current docs are stricter than older summaries.",
                "Revise your two-scenario recommendation if needed.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Self-assess with the capstone rubric",
            minutes=90,
            body=md(
                """
                Read `week_04_production_capstone/lab.py`'s compare path and the capstone rubric in the README.
                Score your current capstone against all five rubric criteria: correctness of policy/side
                effects (25%), input/output validation (20%), offline tests (20%), observability and cost
                (15%), production boundaries (20%). For each criterion, cite a file or test that earns the
                score and write the smallest change that would move it up a level.

                Then run `uv run python -m week_04_production_capstone.lab --offline` and check every claim
                against actual output.
                """
            ),
            tasks=(
                "Score each rubric criterion with evidence links.",
                "Write one improvement per criterion below 'ready'.",
                "Run the offline capstone and verify rubric claims.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Final build and full verification",
            minutes=120,
            body=md(
                """
                Finish the remaining capstone exercises and small improvements from your rubric review. Run the
                whole offline suite: `uv run pytest`, then all four weekly offline labs:
                `uv run python -m week_01_foundations.lab --offline`,
                `uv run python -m week_02_orchestration.lab --offline`,
                `uv run python -m week_03_control_memory.lab --offline`, and
                `uv run python -m week_04_production_capstone.lab --offline`.

                If live credentials are configured, run one final capstone in each SDK with explicit
                approve/deny decisions and record the observed model behavior alongside the deterministic
                guarantees. Never relax a gate because a live model behaved well once. Clean generated
                artifacts and confirm `git status` shows only intended files.
                """
            ),
            tasks=(
                "Finish capstone exercises and rubric improvements.",
                "Run full `uv run pytest` and all four offline labs.",
                "Optionally run both live capstones with explicit decisions.",
                "Clean artifacts and inspect `git status`.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Final quiz and course closeout",
            minutes=60,
            body=md(
                """
                Run `uv run python -m week_04_production_capstone.lab --quiz` and answer all five questions
                before checking explanations. Log any miss with the corrected concept. Then run the Week 4
                offline lab one last time and confirm the project commands in the README still work from a
                clean terminal.
                """
            ),
            tasks=(
                "Take the final quiz and log every miss.",
                "Run a clean offline capstone pass.",
                "Confirm README commands match the current CLI.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Decision memo and next 30 days",
            minutes=60,
            body=md(
                """
                Write a one-page SDK decision memo for a team choosing between the two SDKs. Cover two
                scenarios: an internal coding/workspace agent and a multi-provider customer-support agent.
                For each, state the recommendation, two risks, and the evidence you would collect in a
                two-week spike. Close with a 30-day plan: one live evaluation suite, one observability
                dashboard, one security review, and one upgrade/version-pinning check.

                This completes the 160-hour field manual. Keep the memo with your Week 1–3 notes; it is the
                artifact you can hand to an engineering lead.
                """
            ),
            tasks=(
                "Write the one-page SDK decision memo.",
                "Write the 30-day post-course plan.",
                "Store final notes and stop with a clean working tree.",
            ),
        ),
    ),
    lab="uv run python -m week_04_production_capstone.lab --quiz",
    checkpoint=(
        "Which two runtime risks matter most when choosing between the SDKs for a workspace-heavy agent?",
        "Which claims in your final capstone are proven offline, and which remain live-eval questions?",
        "What is the first production safeguard you would add after this course?",
    ),
    deliverable="A verified full offline suite, a rubric self-assessment with evidence, final quiz logged, and a one-page SDK decision memo plus 30-day plan.",
    sources=(SOURCES["openai_migration"], SOURCES["claude_migration"], SOURCES["openai_testing"], SOURCES["claude_hosting"], SOURCES["claude_security"]),
)

PLAN = WeekLessonPlan(
    week=4,
    summary=(
        "Put the whole course into production shape: compare hosting architectures, walk both capstone "
        "implementations line by line, add denial and injection tests, build an evaluation and observability plan, "
        "and defend an SDK choice with evidence. The week ends with a verified capstone and a decision memo."
    ),
    weekly_project=(
        "Complete the incident-review capstone in both SDKs with rejection/injection tests, an evaluation plan, "
        "a rubric self-assessment, and a one-page SDK decision memo for two realistic scenarios."
    ),
    days=(DAY_1, DAY_2, DAY_3, DAY_4, DAY_5),
)
