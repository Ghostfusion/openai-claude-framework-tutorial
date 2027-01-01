"""Five-day, 40-hour study plan for Week 3 — Control, safety & memory."""

from __future__ import annotations

from tutorial_kit.lesson_plan import (
    LessonSource,
    StudyBlock,
    StudyDay,
    WeekLessonPlan,
    md,
)

SOURCES = {
    "openai_guardrails": LessonSource("OpenAI Agents SDK — guardrails", "https://openai.github.io/openai-agents-python/guardrails/"),
    "openai_hitl": LessonSource("OpenAI Agents SDK — human-in-the-loop", "https://openai.github.io/openai-agents-python/human_in_the_loop/"),
    "openai_sessions": LessonSource("OpenAI Agents SDK — sessions", "https://openai.github.io/openai-agents-python/sessions/"),
    "openai_tracing": LessonSource("OpenAI Agents SDK — tracing", "https://openai.github.io/openai-agents-python/tracing/"),
    "openai_usage": LessonSource("OpenAI Agents SDK — usage", "https://openai.github.io/openai-agents-python/usage/"),
    "openai_results": LessonSource("OpenAI Agents SDK — results", "https://openai.github.io/openai-agents-python/results/"),
    "openai_guardrails_guide": LessonSource("OpenAI Agents guide — guardrails & approvals", "https://developers.openai.com/api/docs/guides/agents/guardrails-approvals"),
    "claude_permissions": LessonSource("Claude Agent SDK — permissions", "https://code.claude.com/docs/en/agent-sdk/permissions"),
    "claude_hooks": LessonSource("Claude Agent SDK — hooks", "https://code.claude.com/docs/en/agent-sdk/hooks"),
    "claude_user_input": LessonSource("Claude Agent SDK — user input & approvals", "https://code.claude.com/docs/en/agent-sdk/user-input"),
    "claude_sessions": LessonSource("Claude Agent SDK — sessions", "https://code.claude.com/docs/en/agent-sdk/sessions"),
    "claude_session_store": LessonSource("Claude Agent SDK — external session storage", "https://code.claude.com/docs/en/agent-sdk/session-storage"),
    "claude_python": LessonSource("Claude Agent SDK — Python reference", "https://code.claude.com/docs/en/agent-sdk/python"),
    "claude_cost": LessonSource("Claude Agent SDK — cost tracking", "https://code.claude.com/docs/en/agent-sdk/cost-tracking"),
    "claude_observability": LessonSource("Claude Agent SDK — OpenTelemetry", "https://code.claude.com/docs/en/agent-sdk/observability"),
    "claude_secure": LessonSource("Claude Agent SDK — secure deployment", "https://code.claude.com/docs/en/agent-sdk/secure-deployment"),
    "claude_hosting": LessonSource("Claude Agent SDK — hosting", "https://code.claude.com/docs/en/agent-sdk/hosting"),
    "claude_features": LessonSource("Claude Code features in the SDK", "https://code.claude.com/docs/en/agent-sdk/claude-code-features"),
    "claude_loop": LessonSource("Claude Agent SDK — agent loop", "https://code.claude.com/docs/en/agent-sdk/agent-loop"),
}

DAY_1 = StudyDay(
    day=1,
    title="Guardrails and trust boundaries",
    focus="Validate inputs, outputs, and tool calls — and know where prompts stop being controls.",
    outcomes=(
        "Place OpenAI input, output, and tool guardrails correctly and choose blocking vs parallel input checks.",
        "Explain why tool outputs and retrieved content are untrusted inputs, not just context.",
        "Write deterministic tests for tripwire behavior and confirm blocking mode prevents model calls.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="From orchestration to control",
            minutes=60,
            body=md(
                """
                Retrieve three Week 2 facts: who owns the reply in a handoff, what a Claude subagent returns to
                its parent, and why `allowed_tools` is pre-approval rather than availability. Then write the
                sentence this week is built around: *a model requesting an action is not authorization to
                perform it.*

                List every point in an agent run where untrusted text can enter: user input, retrieved files
                or logs, MCP tool output, subagent reports, and model-generated arguments. Keep the list; it
                becomes your threat model on Day 5.
                """
            ),
            tasks=(
                "Write three Week 2 retrieval facts.",
                "List five entry points for untrusted text in an agent run.",
                "Define guardrail, approval, permission, and sandbox in one sentence each.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="OpenAI guardrails: input, output, and tool boundaries",
            minutes=90,
            body=md(
                """
                Read the OpenAI [guardrails guide](https://openai.github.io/openai-agents-python/guardrails/)
                and the guardrails/approvals section of the [Agents guide](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals).

                - **Input guardrails** inspect the initial input to the starting agent (and input staged before
                  resume). With `run_in_parallel=True` (the default) they run alongside the agent; with
                  `run_in_parallel=False` they block before the model starts. Choose blocking mode when a
                  model call is expensive or can trigger side effects.
                - **Output guardrails** run on the candidate answer from the agent that produced it. A
                  triggered output guardrail raises an exception instead of returning the result.
                - **Tool guardrails** wrap function-tool calls with input and output checks that can allow,
                  skip, replace output, or raise a tripwire. Use them next to side effects when managers,
                  handoffs, or nested agents make agent-level checks insufficient. Handoff checks always
                  block the destination model.
                - Tripwires are raised as typed exceptions (for example `InputGuardrailTripwireTriggered`).
                  Catch guardrail *service* failures separately; a broken guardrail is not the same as a
                  clean allow.
                - If you pass a session, the runner can save the initial user input even when an input
                  guardrail rejects it. If sensitive input must never be stored, check it before calling the
                  runner.
                """
            ),
            tasks=(
                "Draw a timeline showing parallel vs blocking input guardrails.",
                "Explain why output guardrails belong on the producing agent.",
                "Name two places agent-level guardrails do not cover every tool call.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Read OpenAI guardrails in this repo",
            minutes=90,
            body=md(
                """
                Read `week_03_control_memory/openai_control.py` around `block_secrets_in_input`,
                `block_secrets_in_output`, `build_agent`, and `offline_guardrails_demo`. Compare the guards
                with `week_04_production_capstone/domain.py`'s `evaluate_input` and `evaluate_output`: the
                capstone keeps pure policy in shared domain code and adapts it to each SDK.

                Read the guardrail tests in `week_03_control_memory/tests/test_week_03.py` and the capstone
                guard tests in `week_04_production_capstone/tests/test_week_04.py` to see the same rules tested
                directly and through the runner. Note how the offline test asserts the blocking input guardrail
                prevented model calls. Explain why `run_in_parallel=False` is a safety/cost choice in that
                test rather than the SDK default.
                """
            ),
            tasks=(
                "Annotate both guardrail functions and their tripwire conditions.",
                "Find the assertion proving zero model calls on rejected input.",
                "Compare SDK guardrails with shared domain checks and list the adaptation layer.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Write guardrail tests that prove boundaries",
            minutes=120,
            body=md(
                """
                Extend the Week 3 guardrails with two tests. First, add a tool guardrail or equivalent check
                around a guarded function tool so invalid side-effect arguments are rejected before execution;
                assert the underlying side effect never ran. Second, add an output guardrail test where a tool
                error produces a string instead of a Pydantic model and the guardrail fails safely rather than
                crashing on attribute access.

                Also add a test documenting the session side effect: when a session is passed and the input
                guardrail trips, what does the session contain? Do not assume; observe the actual behavior in
                the installed version and write the test to lock down the behavior you want. If the behavior is
                undesirable, perform the check before the runner and test that path too.
                """
            ),
            tasks=(
                "Add a pre-execution tool guardrail test with a side-effect spy.",
                "Add a string-output guardrail test for the tool-error case.",
                "Observe and document the session + rejected-input behavior in a test.",
                "Run `uv run pytest week_03_control_memory/tests`.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Run the guardrail demo and inspect failures",
            minutes=60,
            body=md(
                """
                Run `uv run python -m week_03_control_memory.lab --offline`. For the OpenAI guardrail section,
                record which input trips the guardrail, whether the model is called, and what exception or
                message the application receives. Then run the Week 3 tests verbosely.

                Introduce a deliberate flaw (for example invert the pattern) and watch the test fail. Revert it
                so the working tree is clean.
                """
            ),
            tasks=(
                "Run the offline lab and log guardrail outputs.",
                "Run tests verbosely and map each guardrail test to a boundary.",
                "Break one guardrail, observe the failure, and revert.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Guardrail placement rules",
            minutes=60,
            body=md(
                """
                Write four placement rules in your own words: initial input, final answer, next to a side
                effect, and before storage. For each, name the failure mode it prevents and one thing it
                cannot prevent (for example, prompt injection inside retrieved content that never reaches a
                guardrail).

                Tomorrow you move from validation to human approval and durable state: pausing a run, persisting
                `RunState`, and carrying conversation memory with sessions.
                """
            ),
            tasks=(
                "Write the four guardrail placement rules.",
                "Name one limitation of guardrails for each placement.",
                "Read the Day 2 sources on HITL and sessions.",
            ),
        ),
    ),
    lab="uv run python -m week_03_control_memory.lab --offline",
    checkpoint=(
        "What is the default `run_in_parallel` value for input guardrails, and when should you turn it off?",
        "Why do input/output guardrails not cover every tool call in a multi-agent workflow?",
        "What happens to initial input in a session when an input guardrail rejects the run?",
    ),
    deliverable="Guardrail tests proving blocking input validation, tool-boundary enforcement, and safe output failure, with observed session behavior documented.",
    sources=(SOURCES["openai_guardrails"], SOURCES["openai_guardrails_guide"], SOURCES["openai_results"], SOURCES["claude_secure"]),
)

DAY_2 = StudyDay(
    day=2,
    title="OpenAI approvals, state, and sessions",
    focus="Pause before side effects, persist the exact decision, and control conversation memory.",
    outcomes=(
        "Implement and test the OpenAI approval lifecycle using `needs_approval`, interruptions, and `RunState`.",
        "Choose a conversation-memory strategy and use `SQLiteSession` without duplicating context.",
        "Inspect tracing and usage surfaces while protecting sensitive data.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Approval lifecycle from memory",
            minutes=60,
            body=md(
                """
                Reconstruct the OpenAI human-in-the-loop lifecycle from memory: how a tool declares approval,
                what the runner records when it pauses, where pending approvals live on the result, how you
                approve or reject them, and how the same run resumes. Then read the
                [HITL guide](https://openai.github.io/openai-agents-python/human_in_the_loop/) and fill gaps.
                Pay attention to whether `RunState.from_json` is sync or async in this pinned version.
                """
            ),
            tasks=(
                "Write the six-step approval lifecycle from memory.",
                "Check it against the official HITL guide.",
                "Identify the exact result fields that expose pending approvals.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Approvals, sessions, tracing, and usage",
            minutes=90,
            body=md(
                """
                Read the OpenAI [HITL guide](https://openai.github.io/openai-agents-python/human_in_the_loop/),
                [sessions overview](https://openai.github.io/openai-agents-python/sessions/), and
                [tracing guide](https://openai.github.io/openai-agents-python/tracing/).

                **Approvals:** a tool declares `needs_approval=True` or a callable policy. The runner pauses
                before executing the tool and returns interruptions with tool name, arguments, and call ID.
                Approve or reject on the `RunState`, serialize with `to_json()`, restore asynchronously with
                `RunState.from_json(agent, payload)` in this version, and resume with `Runner.run(agent, state)`.
                Never start a fresh user turn to resume. Treat serialized state as trusted application data and
                bind approval to the exact arguments displayed.

                **Sessions:** choose one memory strategy per conversation: local replay with
                `to_input_list()`, a session (`SQLiteSession` or another implementation), server-managed
                `conversation_id`, or `previous_response_id`. Mixing strategies can duplicate context. Sessions
                support merge settings, retrieval limits, and `pop_item` corrections; SQLite storage is a trust
                boundary because history may contain sensitive text.

                **Tracing and usage:** tracing is enabled by default and captures runs, generations, tools,
                guardrails, and handoffs. Disable it globally or per run when needed; tracing is unavailable
                under OpenAI ZDR policies. Use `workflow_name`, `group_id`, and metadata to organize traces,
                and redact sensitive data with a custom processor before export. Usage lives on
                `result.context_wrapper.usage`; failed and streamed turns can leave totals incomplete.
                """
            ),
            tasks=(
                "List three choices for conversation memory and one risk of mixing them.",
                "Explain why approval must bind to exact tool arguments.",
                "Write two ways to keep sensitive data out of traces.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Read approvals and sessions in `openai_control.py`",
            minutes=90,
            body=md(
                """
                Read `week_03_control_memory/openai_control.py` fully with the tests file open. Trace
                `restart_service` with `needs_approval=True`, `offline_approval_demo`, and
                `offline_session_demo`. In the approval demo, identify where the interruption is inspected,
                where approve/reject happens, how `RunState` is serialized and restored, and where the same run
                resumes.

                In the session demo, identify the session ID and database path, how two turns share memory, and
                why the OpenAI tracing helper disables export in offline or OpenRouter modes. Read
                `tutorial_kit/providers.py`'s `openai_tracing_disabled` to confirm.
                """
            ),
            tasks=(
                "Annotate every line of the approval pause/resume path.",
                "Trace both turns of the SQLite session demo.",
                "Explain what `openai_tracing_disabled` changes and when it applies.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Callable approval policy and file-backed state",
            minutes=120,
            body=md(
                """
                Complete three upgrades. First, replace `needs_approval=True` with an async policy callable
                that requires approval only when the requested service is `checkout` or `payments`, and write
                tests for both branches. Second, add a rejection-path test asserting the side effect never runs
                and state stays unchanged. Third, persist a paused run to a temporary JSON file, restore it
                with the async `RunState.from_json`, and verify resuming executes the pending call only after
                approval.

                Finally, create a file-backed `SQLiteSession` in a temp path, run two turns, and inspect stored
                items. Add a test or note on `pop_item` or `clear_session` so you know how to correct memory
                without starting a new store.
                """
            ),
            tasks=(
                "Implement the selective approval callable and test both branches.",
                "Add a rejection test proving no side effect occurs.",
                "Round-trip `RunState` through JSON and resume the same run.",
                "Exercise a file-backed `SQLiteSession` across two turns.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Run approvals and sessions offline and live",
            minutes=60,
            body=md(
                """
                Run `uv run python -m week_03_control_memory.lab --offline`. If your provider route is
                configured, run the live approval path and approve/reject at the prompt, then inspect the trace
                or OpenRouter activity and the result usage. Remember the web UI routes these `[y/N]` prompts
                into browser dialogs; never let a prompt hang unattended.

                Delete any temporary SQLite or workspace artifacts your experiments created.
                """
            ),
            tasks=(
                "Run offline and record approval/session outputs.",
                "If available, exercise live approval and record the resumed output.",
                "Remove temporary databases and scratch files.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Approval state machine",
            minutes=60,
            body=md(
                """
                Draw the approval state machine in five boxes: running → interrupted → awaiting decision →
                approved/rejected → resumed/completed. Label what is persisted in `RunState`, what the
                interruption contains, and what must never be reconstructed from user input. Then write one
                sentence on why a session is not a replacement for `RunState`.

                Tomorrow: Claude's layered permission system and fail-closed hooks.
                """
            ),
            tasks=(
                "Draw and label the approval state machine.",
                "Write why `RunState` and sessions solve different problems.",
                "Read the Claude permissions evaluation-order section before Day 3.",
            ),
        ),
    ),
    lab="uv run python -m week_03_control_memory.lab --offline",
    checkpoint=(
        "What does an interrupted OpenAI run contain, and how do you resume the exact call?",
        "Why is `RunState.from_json` awaited in this course?",
        "Why should you avoid mixing local replay and server-managed conversation state?",
    ),
    deliverable="A selective approval policy with rejection tests, a JSON round-trip resume test, and a file-backed session experiment.",
    sources=(SOURCES["openai_hitl"], SOURCES["openai_sessions"], SOURCES["openai_tracing"], SOURCES["openai_usage"], SOURCES["openai_guardrails_guide"]),
)

DAY_3 = StudyDay(
    day=3,
    title="Claude permissions and hooks",
    focus="Layer allow/deny rules, permission modes, callbacks, and fail-closed hooks without false security.",
    outcomes=(
        "Explain Claude's permission evaluation order and each permission mode's consequence.",
        "Write a fail-closed `PreToolUse` guard and a `PostToolUse` audit hook for cross-platform paths.",
        "Use `can_use_tool` for approvals while knowing which calls bypass it.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Permission vocabulary retrieval",
            minutes=60,
            body=md(
                """
                Write from memory what you think happens when Claude requests a tool: which list pre-approves,
                which list removes availability, where hooks run, and whether `can_use_tool` sees every call.
                Then read "How permissions are evaluated" in the
                [Claude permissions guide](https://code.claude.com/docs/en/agent-sdk/permissions) and mark every
                correction in a different color.

                The security-critical sentence to internalize: `allowed_tools` is a pre-approval list, not an
                availability limit or a complete authorization system.
                """
            ),
            tasks=(
                "Write your predicted permission evaluation order.",
                "Correct it using the official permissions guide.",
                "Mark the step where `can_use_tool` is consulted.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Evaluation order, modes, hooks, and approvals",
            minutes=90,
            body=md(
                """
                Read the Claude [permissions guide](https://code.claude.com/docs/en/agent-sdk/permissions) and
                [hooks guide](https://code.claude.com/docs/en/agent-sdk/hooks), then the
                [user input guide](https://code.claude.com/docs/en/agent-sdk/user-input).

                Permission evaluation order: **hooks → deny rules → ask rules → permission mode → allow rules
                → `can_use_tool`**. A hook returning `allow` does not skip later deny or ask rules. Deny rules
                (`disallowed_tools` and settings) apply even in `bypassPermissions`. Ask rules go to
                `can_use_tool` (or are denied in `dontAsk`). Auto-approved calls (allow rules, `acceptEdits`,
                `bypassPermissions`) skip `can_use_tool`; use a `PreToolUse` hook if you need to inspect them.
                Prefer `allowed_tools` over broad modes for MCP tools, and remove unused tools with
                `disallowed_tools` or the `tools` list.

                Hooks in this SDK are programmatic callbacks in your app process. Available Python hooks
                include `PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `Stop`, `SubagentStop`,
                `UserPromptSubmit`, `PreCompact`, and `Notification`; Python exposes fewer events than
                TypeScript, so verify the compatibility table before designing around one. `PreToolUse` can
                deny, allow, ask, defer, or modify input; `PostToolUse` is good for audit. `HookMatcher`
                `on_failure="block"` makes a crashing hook fail closed; the default often treats failure as no
                decision. A `Write|Edit` hook does not cover `Bash`, and hooks are not a sandbox.
                `can_use_tool` returns `PermissionResultAllow(updated_input=...)` or
                `PermissionResultDeny(message=...)`; the deny message returns to Claude so it can adjust.
                Bind approvals to the exact arguments you saw.
                """
            ),
            tasks=(
                "Write the six-step permission order from memory after closing the docs.",
                "Explain why a hook allow cannot override a deny rule.",
                "List what a PreToolUse hook cannot protect against.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Read Claude policy code and hooks",
            minutes=90,
            body=md(
                """
                Read `week_03_control_memory/claude_control.py` fully. Follow `is_protected_path` — including
                Windows/POSIX slash normalization and `.env.example` exemptions — then
                `protect_sensitive_files`, `audit_tool_use`, `write_incident_note`,
                `make_approval_callback`, and `build_options`. In `build_options`, map every control:
                `allowed_tools` pre-approves reads; `disallowed_tools` removes shell/write built-ins;
                `write_incident_note` is intentionally not pre-approved so it reaches `can_use_tool`; the
                `PreToolUse` matcher protects `Write|Edit` with fail-closed `on_failure="block"`; the custom
                handler independently refuses traversal and protected names.

                Read the Week 3 tests and identify which protections are layered (hook + handler + permission
                list) and why defense in depth matters.
                """
            ),
            tasks=(
                "Trace a `.env` write through the hook and permissions.",
                "Trace a workspace note write through `can_use_tool` and the handler.",
                "List three independent layers that prevent the same class of harm.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Harden hooks and approval tests",
            minutes=120,
            body=md(
                """
                Add tests and one improvement. First, add a bypass test proving the `.env` hook does not match
                `incident-note.md` and that `.env.example` remains allowed. Second, add mixed-case Windows path
                tests (`C:\\Work\\Secrets\\.ENV`, `C:\\Work\\project\\.Env.Local`, a path under `secrets/`) and
                confirm the normalizer handles them. Third, add a test proving `PreToolUse` fails closed for a
                malformed input when `on_failure="block"` is configured. Fourth, implement or test a
                `can_use_tool` binding check that re-asks if the requested file path changes after approval.

                Keep `Bash` removed and document that a file-write hook alone would not catch shell redirection.
                Run the Week 3 tests after each layer.
                """
            ),
            tasks=(
                "Add hook bypass and path-normalization tests.",
                "Test fail-closed behavior for malformed hook input.",
                "Add an approval-binding test for changed arguments.",
                "Run `uv run pytest week_03_control_memory/tests`.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Observe Claude denial and approval",
            minutes=60,
            body=md(
                """
                Run the Week 3 offline lab and inspect the Claude section: hook denial, approval callback with
                an injected decision, and the custom write handler. If live credentials are configured, run the
                live path and watch `.env` get refused by policy before approval, then approve or deny the
                incident-note write. In the web UI these prompts appear as dialogs; answer each one so the run
                does not hang.

                After any live write, remove generated files from `week_03_control_memory/workspace/` so only
                `README.md` remains.
                """
            ),
            tasks=(
                "Run offline and record the Claude denial/approval behavior.",
                "If available, run live, make a decision, and inspect the final message.",
                "Clean generated workspace files.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Layered policy review",
            minutes=60,
            body=md(
                """
                Write a five-item security review for a file-writing agent: availability list, pre-approval
                list, permission mode, PreToolUse policy, PostToolUse audit, and approval callback. For each,
                write what it prevents and what it misses. Conclude with the one sentence you would put on a
                design review: *never rely on a prompt where a deterministic hook can enforce the rule.*

                Tomorrow: Claude sessions, cost accounting, and OpenTelemetry.
                """
            ),
            tasks=(
                "Complete the five-item security review.",
                "Write the design-review sentence in your own words.",
                "Skim the Claude cost-tracking and observability docs.",
            ),
        ),
    ),
    lab="uv run python -m week_03_control_memory.lab --offline",
    checkpoint=(
        "What is the order of Claude permission evaluation, and where can hook decisions be overridden?",
        "Why does `allowed_tools=['Read']` fail as a read-only policy?",
        "What does `on_failure='block'` on a `HookMatcher` change?",
    ),
    deliverable="Hardened Claude hook and approval tests covering bypass attempts, mixed-case Windows paths, fail-closed behavior, and argument binding.",
    sources=(SOURCES["claude_permissions"], SOURCES["claude_hooks"], SOURCES["claude_user_input"], SOURCES["claude_secure"]),
)

DAY_4 = StudyDay(
    day=4,
    title="Claude sessions, cost, and observability",
    focus="Carry state across turns, separate main-loop tokens from subagent spend, and export useful telemetry.",
    outcomes=(
        "Choose between `query()`, `ClaudeSDKClient`, resume, continue, and fork session patterns.",
        "Interpret Claude usage and cost fields honestly, including subagents and budget overshoot.",
        "Map Claude OpenTelemetry configuration and spans to an operational question.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Session and billing recall",
            minutes=60,
            body=md(
                """
                Answer from memory: what does a Claude session contain, where are transcripts stored, what is
                the difference between `query()` and `ClaudeSDKClient`, and whether `total_cost_usd` is a bill.
                Then check the [sessions guide](https://code.claude.com/docs/en/agent-sdk/sessions) and
                [cost tracking guide](https://code.claude.com/docs/en/agent-sdk/cost-tracking).
                """
            ),
            tasks=(
                "Answer the four recall prompts.",
                "Verify answers against official docs.",
                "Write one question about cross-host resume.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Session persistence, cost fields, and OpenTelemetry",
            minutes=90,
            body=md(
                """
                Read the Claude [sessions](https://code.claude.com/docs/en/agent-sdk/sessions),
                [session storage](https://code.claude.com/docs/en/agent-sdk/session-storage),
                [cost tracking](https://code.claude.com/docs/en/agent-sdk/cost-tracking), and
                [observability](https://code.claude.com/docs/en/agent-sdk/observability) guides.

                **Sessions:** the SDK writes JSONL transcripts under the Claude config dir (by default
                `~/.claude/projects/<encoded-cwd>/`). `query()` creates a new session by default;
                `continue_conversation=True` resumes the most recent session in the cwd; `resume=session_id`
                resumes a specific session; `fork_session=True` branches it. `ClaudeSDKClient` holds one
                session across `query()` calls in a process and supports interrupts. Sessions persist
                conversation, not filesystem changes; use file checkpointing for edit rollback. For stateless
                containers/serverless hosts, configure a `SessionStore` to mirror transcripts so another host
                can resume; alert on `mirror_error` messages.

                **Cost:** `ResultMessage.usage` covers the main loop only and excludes subagent tokens;
                `model_usage` includes subagents by model. `total_cost_usd` is a client-side estimate from a
                bundled price table, not authoritative billing. `AssistantMessage.usage` is per-step; parallel
                tool calls share a message ID, so dedupe when aggregating. Per-step output tokens can be
                placeholders; read output totals from result messages. In streaming input mode totals
                accumulate across turns. `max_budget_usd` can overshoot by one response plus running subagents.

                **OTel:** telemetry is emitted by the CLI when enabled with `CLAUDE_CODE_ENABLE_TELEMETRY=1`
                plus exporter variables. Traces also require the enhanced telemetry beta flag; metrics and logs
                use their own exporter settings. SDK propagates W3C `TRACEPARENT`/`TRACESTATE` so
                `claude_code.interaction` nests under your app span. Spans include `claude_code.llm_request`,
                `claude_code.tool`, and children `blocked_on_user`/`execution`. Content is structural by
                default; opt-in flags add prompts/tool content. Do not use the console exporter inside the SDK
                because stdout is the message channel.
                """
            ),
            tasks=(
                "Create a four-row table: new, continue, resume, fork.",
                "Write the difference between `usage` and `model_usage`.",
                "List the env vars needed for OTel traces vs metrics/logs.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Read the Claude multi-turn and provider code",
            minutes=90,
            body=md(
                """
                Read the `ClaudeSDKClient` usage in `week_03_control_memory/claude_control.py`'s live demo,
                the `build_options` access controls, and `tutorial_kit/claude_io.py`'s message handling. Then
                inspect `tutorial_kit/providers.py`'s `claude_env` and `claude_live_model` to see how the
                runtime is configured for OpenRouter without exposing values. Read the Week 3 tests that
                exercise session/options behavior.

                Write down what `ClaudeSDKClient` does that `query()` cannot do in Python, and what this repo
                deliberately leaves for live-only verification.
                """
            ),
            tasks=(
                "Trace the multi-turn session demo and record turn boundaries.",
                "Explain how subprocess environment overrides are passed without printing secrets.",
                "List two session behaviors only exercisable with the real CLI.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Session resume, budget, and telemetry exercises",
            minutes=120,
            body=md(
                """
                Complete three exercises in scratch code or documented functions. First, capture a Claude
                `session_id` from a live run (if available) and resume it in a second `query()` with a
                follow-up question; explain why the second call sees the first turn's context. If live is not
                available, write the exact call shape and test the option wiring offline. Second, set
                `max_budget_usd=0.25` in a test configuration and write a note explaining why actual spend can
                exceed it. Third, write a small pure function that normalizes a captured cost report into
                main-loop tokens, subagent tokens, and an `estimate: true` flag; add a unit test with fixed
                numbers.

                Draft an OTel environment matrix: variable, value, what it enables, and where you would set
                it (host environment vs per-session). Do not add console exporters in SDK processes.
                """
            ),
            tasks=(
                "Implement or document resume-by-session-id with a follow-up turn.",
                "Write a tested cost-normalization helper that flags estimates.",
                "Draft the OTel env matrix with exporter and trace-context flags.",
                "Run `uv run pytest week_03_control_memory/tests`.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Observe session and usage output",
            minutes=60,
            body=md(
                """
                Run the Week 3 offline lab; if live is configured, run the Claude multi-turn part and record
                `session_id`, result subtype, `usage`, `model_usage`, and `total_cost_usd` as an estimate
                label. Compare main-loop-only numbers with total-estimate numbers; do not treat them as
                interchangeable.

                If you enabled any OTel configuration, verify it against a local collector only and keep
                content-capture flags off unless you have a privacy reason and redaction plan.
                """
            ),
            tasks=(
                "Run offline and record any usage/session fields shown.",
                "If available, run live multi-turn and record session/cost labels.",
                "Verify no secret or content capture is enabled unintentionally.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Cost and observability worksheet",
            minutes=60,
            body=md(
                """
                Write a half-page worksheet: for an agent handling 1,000 sessions/day, list the three numbers
                you would put on a dashboard, the two cost fields you would never present as an invoice, and
                the trace span you would use to diagnose "why did the tool wait?" (look for
                `blocked_on_user` or `execution`). Compare OpenAI tracing vs Claude OTel in two sentences.

                Tomorrow: assemble the cross-SDK threat model and review Week 3.
                """
            ),
            tasks=(
                "Write the cost/observability worksheet.",
                "Compare OpenAI tracing and Claude OTel briefly.",
                "Collect all Week 3 questions for Day 5.",
            ),
        ),
    ),
    lab="uv run python -m week_03_control_memory.lab --offline",
    checkpoint=(
        "What is the difference between `continue_conversation`, `resume`, and `fork_session`?",
        "Why does `ResultMessage.usage` under-report total agent work when subagents are used?",
        "Which OpenTelemetry variable must be set for Claude trace export, and why avoid the console exporter?",
    ),
    deliverable="A session-resume exercise or wiring test, a tested cost-normalization helper, and an OTel environment matrix.",
    sources=(SOURCES["claude_sessions"], SOURCES["claude_session_store"], SOURCES["claude_python"], SOURCES["claude_cost"], SOURCES["claude_observability"]),
)

DAY_5 = StudyDay(
    day=5,
    title="Threat model and cross-SDK review",
    focus="Combine guardrails, approvals, hooks, and memory into a defensible control design.",
    outcomes=(
        "Produce a threat model mapping assets, entry points, and deterministic controls for both SDKs.",
        "Identify multi-tenant and hosting isolation gaps that `setting_sources=[]` does not close.",
        "Finish Week 3 exercises, pass the quiz, and prepare for the capstone.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Control-plane retrieval",
            minutes=60,
            body=md(
                """
                Build a retrieval grid from memory: OpenAI input guardrail default, OpenAI approval resume
                boundary, OpenAI session strategies, Claude permission order, Claude fail-closed hook setting,
                Claude session resume options, and Claude cost estimate warning. Mark Red/Yellow/Green and
                verify your Red cells first.
                """
            ),
            tasks=(
                "Complete the seven-row control retrieval grid.",
                "Verify every Red cell in official docs.",
                "Write one sentence on why prompts are not authorization.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Secure deployment, multi-tenant boundaries, and tracing privacy",
            minutes=90,
            body=md(
                """
                Read the Claude [secure deployment guide](https://code.claude.com/docs/en/agent-sdk/secure-deployment)
                and [hosting guide](https://code.claude.com/docs/en/agent-sdk/hosting) sections on isolation
                and multi-tenancy. Then review OpenAI tracing sensitive-data guidance and session storage
                trust notes.

                For Claude, `setting_sources=[]` skips user/project/local settings and `CLAUDE.md`, but some
                host-level inputs still load: managed policy, `~/.claude.json`, auto memory, and connectors.
                Multi-tenant isolation requires per-tenant `cwd`, per-tenant `CLAUDE_CONFIG_DIR`, per-tenant
                session storage, disabling auto memory (`CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`), and egress
                controls. For any local agent, treat repository files, logs, MCP outputs, and other agents'
                messages as untrusted context that can attempt prompt injection.

                For OpenAI, your process owns the trust boundary: guardrails, tool validation, session
                storage, approvals, and trace redaction. Serialized `RunState` and session databases may hold
                sensitive data; protect them like any other application datastore.
                """
            ),
            tasks=(
                "List four host-level inputs that can load despite `setting_sources=[]`.",
                "Write the multi-tenant isolation checklist for Claude.",
                "Name three places sensitive data can land in OpenAI or Claude systems.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Review both control modules and their tests",
            minutes=90,
            body=md(
                """
                Read `week_03_control_memory/lab.py` (`compare`, offline/live), the Week 3 README exercises, and
                the full Week 3 test file. Compare the OpenAI approval path and Claude hook/approval path
                side by side: what pauses, who decides, what is persisted, and what a denial leaves behind.
                Then inspect `week_04_production_capstone/domain.py` as the Week 4 preview of shared policy
                functions and path allowlists.

                Run `uv run python -m week_03_control_memory.lab --offline` and read the compare output. Note
                any control you would add before letting an agent write files or restart services.
                """
            ),
            tasks=(
                "Create a side-by-side table of OpenAI vs Claude pause/decide/resume mechanisms.",
                "Run the offline comparison and note gaps.",
                "Read the Week 4 domain policy module as a bridge.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Finish Week 3 exercises and add a control test",
            minutes=120,
            body=md(
                """
                Complete the remaining Week 3 README exercises: typed output guardrail handling, selective
                approval policy, hook bypass/path tests, budget cap note, and session resume. Then add one
                end-to-end control test of your own: a fake write or restart flow where denial leaves state
                unchanged, approval executes exactly once, and a second changed argument triggers a fresh
                decision.

                Run `uv run pytest week_03_control_memory/tests` and
                `uv run python -m week_03_control_memory.lab --offline`. If you add a live test, make the
                approval decision explicit and never hang. Clean generated workspace files afterward.
                """
            ),
            tasks=(
                "Complete or document each Week 3 README exercise.",
                "Add the end-to-end denial/approval control test.",
                "Run Week 3 tests and offline lab.",
                "Restore workspace and check `git status`.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Week 3 quiz and final pass",
            minutes=60,
            body=md(
                """
                Run `uv run python -m week_03_control_memory.lab --quiz`. Answer all five before reading the
                explanations; for misses, write the correct rule and the tempting mistake. Then run the offline
                lab cleanly one final time.
                """
            ),
            tasks=(
                "Take the quiz and log every miss.",
                "Run a final clean offline pass.",
                "Remove scratch files and confirm tests pass.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Threat model memo and Week 4 bridge",
            minutes=60,
            body=md(
                """
                Write a one-page threat model with five rows: asset, entry point, attack/failure, deterministic
                control, residual risk. Cover prompt injection via retrieved text, unauthorized side effect,
                secret exfiltration, cross-tenant memory leakage, and misleading cost/telemetry. This memo is
                the foundation for the Week 4 capstone security review.

                Preview Week 4: deploy the incident-review capstone with typed evidence, approval-gated
                restarts, tracing, tests, and a decision memo. Skim the Week 4 README and `domain.py` before
                stopping.
                """
            ),
            tasks=(
                "Write the five-row threat model memo.",
                "List two Week 4 questions to answer tomorrow.",
                "Skim the Week 4 README and capstone domain.",
            ),
        ),
    ),
    lab="uv run python -m week_03_control_memory.lab --quiz",
    checkpoint=(
        "What does `setting_sources=[]` isolate, and what can still load around it?",
        "Why is a denied approval not enough unless state also remains unchanged?",
        "Where can sensitive data end up even when trace export is disabled?",
    ),
    deliverable="Completed Week 3 controls and tests, quiz logged, and a five-row threat model memo covering both runtimes.",
    sources=(SOURCES["claude_secure"], SOURCES["claude_hosting"], SOURCES["claude_features"], SOURCES["openai_tracing"], SOURCES["openai_sessions"], SOURCES["claude_loop"]),
)

PLAN = WeekLessonPlan(
    week=3,
    summary=(
        "Move from guardrails to enforcement: validate inputs and tools, pause OpenAI runs for approval, layer "
        "Claude permissions and hooks, carry session memory, and interpret tracing and cost honestly. The week "
        "ends with a cross-SDK threat model that feeds directly into the capstone."
    ),
    weekly_project=(
        "Harden the Week 3 approval and hook tests, add one end-to-end denial/approval control test, and write a "
        "five-row threat model memo for the Lumen operations agent."
    ),
    days=(DAY_1, DAY_2, DAY_3, DAY_4, DAY_5),
)
