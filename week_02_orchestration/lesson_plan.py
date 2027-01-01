"""Five-day, 40-hour study plan for Week 2 — Tools, MCP & orchestration."""

from __future__ import annotations

from tutorial_kit.lesson_plan import (
    LessonSource,
    StudyBlock,
    StudyDay,
    WeekLessonPlan,
    md,
)

SOURCES = {
    "openai_multi": LessonSource("OpenAI Agents SDK — agent orchestration", "https://openai.github.io/openai-agents-python/multi_agent/"),
    "openai_handoffs": LessonSource("OpenAI Agents SDK — handoffs", "https://openai.github.io/openai-agents-python/handoffs/"),
    "openai_tools": LessonSource("OpenAI Agents SDK — tools", "https://openai.github.io/openai-agents-python/tools/"),
    "openai_mcp": LessonSource("OpenAI Agents SDK — MCP", "https://openai.github.io/openai-agents-python/mcp/"),
    "openai_testing": LessonSource("OpenAI Agents SDK — testing", "https://openai.github.io/openai-agents-python/testing/"),
    "openai_hitl": LessonSource("OpenAI Agents SDK — human-in-the-loop", "https://openai.github.io/openai-agents-python/human_in_the_loop/"),
    "openai_orchestration": LessonSource("OpenAI Agents guide — orchestration", "https://developers.openai.com/api/docs/guides/agents/orchestration"),
    "claude_subagents": LessonSource("Claude Agent SDK — subagents", "https://code.claude.com/docs/en/agent-sdk/subagents"),
    "claude_mcp": LessonSource("Claude Agent SDK — MCP", "https://code.claude.com/docs/en/agent-sdk/mcp"),
    "claude_tools": LessonSource("Claude Agent SDK — custom tools", "https://code.claude.com/docs/en/agent-sdk/custom-tools"),
    "claude_permissions": LessonSource("Claude Agent SDK — permissions", "https://code.claude.com/docs/en/agent-sdk/permissions"),
    "claude_tool_search": LessonSource("Claude Agent SDK — tool search", "https://code.claude.com/docs/en/agent-sdk/tool-search"),
    "claude_loop": LessonSource("Claude Agent SDK — agent loop", "https://code.claude.com/docs/en/agent-sdk/agent-loop"),
    "claude_tools_ref": LessonSource("Claude Code tools reference", "https://code.claude.com/docs/en/tools-reference"),
    "mcp_arch": LessonSource("MCP — architecture overview", "https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture"),
    "mcp_servers": LessonSource("MCP — understanding servers", "https://modelcontextprotocol.io/docs/2026-07-28/learn/server-concepts"),
    "mcp_local_security": LessonSource("MCP — local server security", "https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security"),
    "mcp_python_run": LessonSource("MCP Python SDK — stdio and Streamable HTTP", "https://py.sdk.modelcontextprotocol.io/run/"),
    "mcp_v2": LessonSource("MCP Python SDK v2 — FastMCP renamed to MCPServer", "https://py.sdk.modelcontextprotocol.io/v2/migration/#fastmcp-renamed-to-mcpserver"),
}

DAY_1 = StudyDay(
    day=1,
    title="Orchestration thinking",
    focus="When to split one agent into a team — and who should own the final answer.",
    outcomes=(
        "Choose between a single agent, a handoff, an agent-as-tool, and a Claude subagent.",
        "Explain the ownership and context tradeoffs of each orchestration pattern.",
        "Run the Week 2 offline lab and identify which pattern each demo exercises.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Bridge from Week 1",
            minutes=60,
            body=md(
                """
                Retrieve five Week 1 facts without notes: who runs the OpenAI loop, who runs the Claude loop,
                how function tools are declared in each SDK, where typed output lives, and what
                `ScriptedModel` can prove. Then write one sentence: what makes a single agent insufficient?

                Common honest answers are different tool permissions, different instructions, different
                context budgets, or different ownership of the next reply. If you cannot name the forcing
                constraint, keep the workflow single-agent.
                """
            ),
            tasks=(
                "Write five retrieval facts from Week 1.",
                "List three conditions that justify adding a second agent.",
                "Read the Week 2 learning objectives and circle the terms you cannot yet define.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Three patterns, three ownership contracts",
            minutes=90,
            body=md(
                """
                Read [OpenAI agent orchestration](https://openai.github.io/openai-agents-python/multi_agent/),
                [handoffs](https://openai.github.io/openai-agents-python/handoffs/), and the Claude
                [subagents guide](https://code.claude.com/docs/en/agent-sdk/subagents).

                - **Handoff (OpenAI):** control of the conversation transfers to another agent. Handoffs are
                  exposed as tools (default name `transfer_to_<agent_name>`), so the routing decision is
                  visible to the model and the trace. `result.last_agent` tells you who finished.
                - **Agent-as-tool (OpenAI):** a manager keeps ownership and calls a specialist as a bounded
                  tool (`specialist.as_tool(...)`). The nested run returns a result to the manager, which
                  synthesizes the final reply.
                - **Subagent (Claude):** the main agent delegates through the `Agent` tool to an
                  `AgentDefinition`. A non-fork subagent gets its own context and system prompt; only its
                  final report returns to the parent. Claude has no direct handoff primitive; the parent stays
                  in control.

                Split only when tool/policy/ownership contracts differ. More agents can mean diluted context,
                accidental delegation loops, and harder evaluation.
                """
            ),
            tasks=(
                "Define handoff, agent-as-tool, and subagent in one sentence each.",
                "Name the SDK's signal for who finished a handoff.",
                "List two failure modes of over-splitting a workflow.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Map the Week 2 code",
            minutes=90,
            body=md(
                """
                Read the module docstrings and public builders in `week_02_orchestration/`:
                `openai_orchestration.py` (`build_triage_agent`, `build_manager_agent`, `_mcp_server`),
                `claude_orchestration.py` (`build_options`, `mcp_server_map`, the `AgentDefinition` entries),
                and `lab.py`. Note the shared pieces: `service_data` is not duplicated here, but the MCP
                server in `tutorial_kit/mcp_runbooks.py` is shared across both SDKs.

                Create a sketch with boxes: a user message entering a router, a specialist receiving the
                handoff, a manager calling a specialist as a tool, and a Claude main agent spawning a
                subagent. Put the file/function next to each box.
                """
            ),
            tasks=(
                "Draw the four orchestration shapes and label each with a repo function.",
                "Identify which files are shared between SDKs and which are runtime-specific.",
                "Write one question per demo you do not understand.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Write a Lumen orchestration decision record",
            minutes=120,
            body=md(
                """
                Design (do not implement yet) orchestration for four fictional Lumen requests: a checkout
                latency question needing log analysis; a runbook lookup; a refund eligibility check requiring
                payment data; and a multi-step incident review. For each, choose single agent, handoff,
                agent-as-tool, or Claude subagent, and justify the choice with ownership, tool least
                privilege, context isolation, and evaluation cost.

                Use this template: Request → Owner of final reply → Specialists → Tools per specialist →
                Context passed → How you will test it offline and live. Include one case where you keep a
                single agent and explain why splitting would be over-engineering.
                """
            ),
            tasks=(
                "Complete the four-row orchestration decision record.",
                "For each row, write one offline test and one live evaluation question.",
                "Mark which decisions will differ between OpenAI and Claude, and why.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Run the Week 2 offline lab",
            minutes=60,
            body=md(
                """
                Run `uv run python -m week_02_orchestration.lab --offline`. For each output block write
                whether it demonstrates handoff, agents-as-tools, an MCP server call, or Claude configuration.
                For the OpenAI handoff, find `last_agent`; for the manager demo, notice the top-level agent
                remains the manager; for MCP, notice a real stdio server is spawned.

                Then run `uv run pytest week_02_orchestration/tests -v` and map each test to a pattern.
                """
            ),
            tasks=(
                "Run the offline lab and classify every section.",
                "Run Week 2 tests verbosely and map tests to patterns.",
                "Record one thing offline does not prove about routing.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Ownership rule and Day 2 setup",
            minutes=60,
            body=md(
                """
                Write your ownership rule in three sentences: handoff when ___; agent-as-tool when ___;
                subagent when ___. Add the cost: every extra agent adds context and evaluation surface.
                Tomorrow you implement handoffs and agents-as-tools and inspect how nested approvals and
                history behave.
                """
            ),
            tasks=(
                "Write the three-sentence ownership rule.",
                "List two questions about handoff history or nested approvals for tomorrow.",
                "Skim the OpenAI handoffs reference before stopping.",
            ),
        ),
    ),
    lab="uv run python -m week_02_orchestration.lab --offline",
    checkpoint=(
        "Which pattern has the receiving specialist own the next user turn?",
        "What does `result.last_agent` tell you after an OpenAI run?",
        "Why does a Claude subagent reduce parent context usage compared with doing the work inline?",
    ),
    deliverable="A four-scenario orchestration decision record plus a classification of every Week 2 offline demo.",
    sources=(SOURCES["openai_multi"], SOURCES["openai_handoffs"], SOURCES["claude_subagents"], SOURCES["openai_orchestration"]),
)

DAY_2 = StudyDay(
    day=2,
    title="OpenAI handoffs and managers",
    focus="Implement ownership transfer and bounded delegation with tests and nested-approval awareness.",
    outcomes=(
        "Implement OpenAI handoffs with routing metadata and inspect `last_agent` and history transfer.",
        "Implement an agents-as-tools manager that keeps ownership and synthesizes the final answer.",
        "Test both patterns deterministically with `ScriptedModel` and explain what remains unproven.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Retrieve handoff vs agent-as-tool",
            minutes=60,
            body=md(
                """
                From memory, write the differences between handoff and agent-as-tool on four axes: who owns
                the final answer, how the specialist is exposed to the model, what history the specialist
                sees, and what `result.last_agent` should be. Then read the handoffs reference section about
                customizing handoffs with `handoff()` and correct any gaps.
                """
            ),
            tasks=(
                "Complete the four-axis comparison from memory.",
                "Check your answers against the official handoffs reference.",
                "Write one question about handoff history filtering.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Handoffs, filters, callbacks, and nested approvals",
            minutes=90,
            body=md(
                """
                Read the OpenAI [handoffs guide](https://openai.github.io/openai-agents-python/handoffs/) and
                the orchestration section of the [Tools guide](https://openai.github.io/openai-agents-python/tools/).

                Handoffs are represented to the model as tools named `transfer_to_<agent_name>` by default. The
                `handoff()` helper customizes the tool name/description, runs `on_handoff` callbacks, and can
                accept an `input_type` or an `input_filter`. By default the new agent sees the entire
                conversation history; an input filter can trim or transform it. After the run,
                `result.last_agent` is the agent that produced the final output.

                `agent.as_tool(tool_name=..., tool_description=...)` wraps a specialist as a nested run while
                the manager stays in control. A nested agent has its own run and context shape, and approvals
                raised inside nested executions surface as interruptions on the outer run, resolved on the
                outer `RunState`. That makes nested tools a natural place for approval-gated side effects.
                """
            ),
            tasks=(
                "List three things `handoff()` can customize or trigger.",
                "Explain how an input filter changes what the receiving agent sees.",
                "State why nested approvals must be handled by the outer run.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Read the OpenAI orchestration module",
            minutes=90,
            body=md(
                """
                Read `week_02_orchestration/openai_orchestration.py` alongside
                `week_02_orchestration/tests/test_week_02.py`. In `build_triage_agent`, find the handoff
                configuration and the scripted call to `transfer_to_network_specialist`; trace where
                `last_agent.name` becomes `"Network specialist"`. In `build_manager_agent`, find
                `network_specialist.as_tool(...)` and trace the three scripted model calls: manager requests
                tool, nested specialist answers, manager synthesizes.

                For each demo, write the sequence of model calls and identify which assertions protect routing
                versus response content.
                """
            ),
            tasks=(
                "Trace the handoff script and list every model call.",
                "Trace the manager script and list every model call.",
                "Identify one assertion that would catch a broken handoff.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Add a payments specialist and a manager variant",
            minutes=120,
            body=md(
                """
                Extend the OpenAI orchestration module with a `payments_specialist` (a small agent with a
                payment-focused instruction and a bounded tool). Add `payments_specialist` to the triage
                router's handoffs and write an offline test that scripts `transfer_to_payments_specialist`
                and asserts `result.last_agent.name`. Keep the specialist's tool set minimal.

                Next, build a manager variant that keeps ownership and calls the network specialist through
                `as_tool(...)`. Script the nested call and assert the top-level `last_agent` remains the
                manager. Compare trace shape and final-output ownership with your handoff test. If you add an
                approval-gated tool inside a nested agent, assert the interruption surfaces on the outer run.
                """
            ),
            tasks=(
                "Add `payments_specialist` and a scripted handoff test.",
                "Create an `as_tool` manager variant and assert `last_agent` remains the manager.",
                "Add one assertion for tool privacy or approval propagation.",
                "Run `uv run pytest week_02_orchestration/tests`.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Run offline and compare with a live routing decision",
            minutes=60,
            body=md(
                """
                Run the Week 2 offline lab. Then, if your provider route is configured, run the live handoff
                path and inspect `last_agent` and trace/workflow name. Remember that live routing is model
                judgment: a scripted test proves your handoff wiring, not that the model will choose the right
                specialist.

                If you cannot run live, list two prompts you would put in a future evaluation set to test
                routing.
                """
            ),
            tasks=(
                "Run the offline lab and note handoff/manager outputs.",
                "If available, run live and record `last_agent`; otherwise write two eval prompts.",
                "Write one difference between deterministic and live routing coverage.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Pick the control pattern",
            minutes=60,
            body=md(
                """
                Choose one of your four decision-record scenarios and defend handoff versus manager with a
                concrete user experience: does the specialist need to keep talking to the user, or should a
                manager present a single coherent answer? Record the choice and the test that would fail if
                someone switched patterns by accident. Tomorrow: MCP, the shared wire between both SDKs.
                """
            ),
            tasks=(
                "Record the chosen pattern and UX rationale for one scenario.",
                "Write the test that pins the ownership contract.",
                "Read the MCP architecture overview before Day 3.",
            ),
        ),
    ),
    lab="uv run python -m week_02_orchestration.lab --offline",
    checkpoint=(
        "What default tool name does OpenAI give a handoff, and what does an input filter change?",
        "Why does a manager using `as_tool` keep ownership of the final answer?",
        "Where do approvals inside a nested agent-as-tool execution get resolved?",
    ),
    deliverable="A tested `payments_specialist` handoff plus an `as_tool` manager variant, with ownership assertions.",
    sources=(SOURCES["openai_handoffs"], SOURCES["openai_tools"], SOURCES["openai_orchestration"], SOURCES["openai_hitl"], SOURCES["openai_testing"]),
)

DAY_3 = StudyDay(
    day=3,
    title="MCP from first principles",
    focus="One stdio server, two SDK clients, and a security boundary you have to own.",
    outcomes=(
        "Explain MCP roles, server features, and the stdio vs Streamable HTTP transports.",
        "Connect the shared runbook MCP server to the OpenAI Agents SDK and inspect tool naming.",
        "Identify the security responsibilities of running a local stdio MCP server.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="MCP vocabulary check",
            minutes=60,
            body=md(
                """
                Without looking, write what you think MCP is, what a host/client/server are, and how stdio
                transport moves JSON-RPC messages. Then read the
                [MCP architecture overview](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture)
                and the [server concepts](https://modelcontextprotocol.io/docs/2026-07-28/learn/server-concepts)
                page to correct your model.

                Key distinction: MCP standardizes how applications expose tools and context to models; it does
                not decide which calls are safe. Tool descriptions are model-visible, and a server's tools run
                with whatever permissions its host process grants it.
                """
            ),
            tasks=(
                "Define host, client, server, and transport.",
                "List the three core server features and who controls each.",
                "Correct your initial definition with one quote or fact from the docs.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Transports, tool discovery, approvals, and MCP security",
            minutes=90,
            body=md(
                """
                Read the [MCP Python SDK transport guide](https://py.sdk.modelcontextprotocol.io/run/) and the
                OpenAI Agents SDK [MCP guide](https://openai.github.io/openai-agents-python/mcp/).

                - **stdio:** the host launches the server as a subprocess and speaks JSON-RPC over stdin/stdout.
                  Never print logs to stdout; that corrupts the protocol. Use stderr for diagnostics.
                - **Streamable HTTP:** the current HTTP transport; older HTTP+SSE servers may still exist.
                  Hosted MCP tools execute on the model provider's side and require a publicly reachable
                  server, unlike local stdio servers.
                - **OpenAI client:** `MCPServerStdio` is used as an async context manager, then passed in
                  `Agent(mcp_servers=[...])`. Local servers can be filtered, traced, and combined with approval
                  policies; prefer read-only tools unless a side effect has an approval boundary.
                - **Security:** a local stdio server is a child process with the host's environment and
                  permissions. Read the [MCP local server security guidance](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security):
                  least privilege, no secrets in tool output, and network egress controls matter.

                In Python MCP SDK v2, `FastMCP` was renamed to `MCPServer`; the tutorial's shared server uses
                the current name.
                """
            ),
            tasks=(
                "Write the stdout rule for stdio servers and why it matters.",
                "Contrast local stdio MCP with hosted MCP on reachability and trust.",
                "List three controls for a local MCP server that exposes side effects.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Read the shared server and OpenAI MCP demo",
            minutes=90,
            body=md(
                """
                Read `tutorial_kit/mcp_runbooks.py` completely. Notice its single read-only tool
                `lookup_runbook(service)` and returning plain text. Then read `_mcp_server`,
                `offline_mcp_demo`, and `live_mcp_demo` in
                `week_02_orchestration/openai_orchestration.py`, and the corresponding test in
                `week_02_orchestration/tests/test_week_02.py`.

                Trace the context manager: launch Python with the server file, initialize the MCP client,
                discover tools, pass them to the agent, let the model request `lookup_runbook`, execute on the
                server process, and return text. Explain why offline MCP is real infrastructure even though
                the model is scripted.
                """
            ),
            tasks=(
                "Annotate the server launch command and lifecycle.",
                "Trace the offline MCP model script and tool result.",
                "Explain why no API key is needed to prove the MCP wire works.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Extend the MCP server and test it through a real client",
            minutes=120,
            body=md(
                """
                Add one new read-only tool to `tutorial_kit/mcp_runbooks.py`, for example `list_runbooks()`
                returning the known service names. Keep its docstring precise and its output deterministic.
                Then exercise it through the OpenAI MCP client in an offline test or short script using
                `MCPServerStdio` as an async context manager: discover the tool and call it, asserting the
                returned text.

                Add one safety check of your choice: reject unknown service input in the server, bound output
                length, or add a test proving no secret-looking string is returned. Do not add a write or
                shell-exec tool to this shared server; side effects belong behind explicit policy and approval
                later in the course.
                """
            ),
            tasks=(
                "Add a read-only MCP tool with deterministic output.",
                "Call it through a real `MCPServerStdio` client and assert the result.",
                "Add one input or output safety check and test it.",
                "Run `uv run pytest week_02_orchestration/tests`.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Offline and live MCP behavior",
            minutes=60,
            body=md(
                """
                Run the Week 2 offline lab and inspect the MCP section. If live credentials are configured,
                run the live MCP demo and observe the model choosing the runbook tool; note whether it asked
                for the right service and how the final answer used the tool output. Live routing is model
                behavior; the MCP transport and server execution are infrastructure you can test offline.

                Check that no server logs were written to stdout and no unsupported transport is mixed into
                the demo.
                """
            ),
            tasks=(
                "Run the offline MCP demo and record the output.",
                "If available, run live MCP and record tool choice and result.",
                "Verify the server writes only protocol messages on stdout.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="MCP vs function tool vs hosted tool",
            minutes=60,
            body=md(
                """
                Make a three-column table: local function tool, stdio MCP tool, hosted MCP tool. Rows:
                where code runs, transport, trust boundary, discovery, approval options, best use case. Write
                one sentence: when would you choose MCP over a plain Python tool in this tutorial?

                Tomorrow you connect the same server to Claude and add programmatic subagents.
                """
            ),
            tasks=(
                "Complete the three-column tool comparison.",
                "Write the one-sentence MCP choice rule.",
                "Skim the Claude MCP and subagents docs before Day 4.",
            ),
        ),
    ),
    lab="uv run python -m week_02_orchestration.lab --offline",
    checkpoint=(
        "Why must a stdio MCP server never log ordinary text to stdout?",
        "What is the difference between local stdio MCP and hosted MCP?",
        "Why is a local stdio server a security boundary the host must manage?",
    ),
    deliverable="A new read-only MCP server tool exercised through a real `MCPServerStdio` client, plus a tool-type comparison table.",
    sources=(SOURCES["mcp_arch"], SOURCES["mcp_servers"], SOURCES["mcp_local_security"], SOURCES["mcp_python_run"], SOURCES["openai_mcp"], SOURCES["mcp_v2"]),
)

DAY_4 = StudyDay(
    day=4,
    title="Claude subagents and MCP",
    focus="Isolated context, restricted tool sets, and two MCP servers from one main agent.",
    outcomes=(
        "Configure Claude programmatic subagents with isolated context and restricted tool availability.",
        "Explain Claude MCP naming, pre-approval, and how tool search changes schema loading.",
        "Add a specialist and tighten subagent permissions with offline tests.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Subagent facts from memory",
            minutes=60,
            body=md(
                """
                Write five facts about Claude subagents before reading: how they are defined in an SDK app,
                what context they receive, what returns to the parent, whether they run in the background, and
                whether `tools` pre-approves or restricts availability. Then check the
                [subagents guide](https://code.claude.com/docs/en/agent-sdk/subagents) and correct each answer.
                """
            ),
            tasks=(
                "Write five subagent facts from memory.",
                "Verify each against the official subagents guide.",
                "Flag any fact that surprised you for the build block.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="AgentDefinition, permissions, and MCP naming",
            minutes=90,
            body=md(
                """
                Read the [subagents guide](https://code.claude.com/docs/en/agent-sdk/subagents), the Claude
                [MCP guide](https://code.claude.com/docs/en/agent-sdk/mcp), and the
                [custom tools guide](https://code.claude.com/docs/en/agent-sdk/custom-tools).

                - `AgentDefinition` requires `description` and `prompt`; optional fields include `tools`,
                  `model`, `mcpServers`, `skills`, `maxTurns`, `permissionMode`, `effort`, and background
                  behavior. Non-fork subagents start with their own context; only their final report returns
                  to the parent.
                - `tools` on a subagent restricts **availability**. It does not pre-approve tools. The main
                  session needs `Agent` in `allowed_tools` to pre-approve subagent invocation; otherwise the
                  call falls through permission handling.
                - MCP tools are named `mcp__<server-key>__<tool-name>`; dots and spaces in the server key become
                  underscores. `allowed_tools` pre-approves listed names; unlisted tools remain visible unless
                  removed by `disallowed_tools` or the `tools` list. This is the week's most security-relevant
                  nuance.
                - In-process SDK MCP servers run Python handlers in your process. External stdio/HTTP servers
                  run elsewhere. Claude supports tool search, which defers SDK MCP tool schemas by default; the
                  model sees names and loads full schemas on demand.
                """
            ),
            tasks=(
                "List four `AgentDefinition` fields and what each controls.",
                "Explain 'availability vs pre-approval' in two sentences.",
                "Write the MCP naming rule and one example.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Read the Claude orchestration module",
            minutes=90,
            body=md(
                """
                Read `week_02_orchestration/claude_orchestration.py` fully. In `build_options`, trace the
                read-only main session: `disallowed_tools` removes `Bash`, `Write`, `Edit`, and notebook
                edits; `allowed_tools` pre-approves read tools, the `Agent` tool, and the MCP tools; the
                `agents` map defines `log_analyst` and `runbook_writer`; the MCP map includes in-process `ops`
                and stdio `runbooks`.

                Read `offline_demo()` and the Week 2 tests. Notice that offline mode invokes the in-process
                `get_latency` handler directly and validates options/subagent definitions; it does not start
                the Claude CLI. Write one thing this proves and one thing it leaves for live evaluation.
                """
            ),
            tasks=(
                "Trace every permission list and the intended tool for subagents.",
                "Identify what the offline Claude demo actually executes.",
                "Write one live-only behavior to evaluate later.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Add a specialist and tighten tool availability",
            minutes=120,
            body=md(
                """
                Add a `payments_specialist` to the Claude `agents` map with a focused prompt and a small
                tool list; include `Agent`-related pre-approval only as needed and verify the definition is
                present in options. Then tighten `runbook_writer` by removing `Glob` and adding a third
                specialist that has no filesystem tools at all, such as a pure classification specialist.

                Add offline tests that assert: the new definitions exist, tool lists are restricted as
                intended, the main session removes write/shell tools, the MCP map contains both servers, and
                the `get_latency` handler returns deterministic text. Finally, explain in comments why a
                missing `allowed_tools` entry does not hide a tool from the model.
                """
            ),
            tasks=(
                "Add a payments specialist to `agents` and assert its configuration.",
                "Tighten `runbook_writer` and add a no-filesystem specialist.",
                "Add tests for tool availability, MCP map, and handler output.",
                "Run `uv run pytest week_02_orchestration/tests`.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Claude offline and live subagent behavior",
            minutes=60,
            body=md(
                """
                Run `uv run python -m week_02_orchestration.lab --offline`. If your provider route is
                configured, run the live Claude orchestration demo and observe delegation, background
                subagents, and how the main agent synthesizes the final answer. The main agent owns the
                final reply; subagent intermediate tool calls do not enter its context.

                Record any model-specific warnings separately from errors, and note whether the model waited
                for subagent reports before finalizing.
                """
            ),
            tasks=(
                "Run the offline lab and record the Claude options output.",
                "If available, run live and observe delegation and report synthesis.",
                "Write one prompt change that would make waiting on subagents explicit.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Cross-SDK orchestration table",
            minutes=60,
            body=md(
                """
                Build a comparison table for handoff, agent-as-tool, and Claude subagent: ownership, context
                isolation, how to restrict tools, how approvals surface, and what the offline test can prove.
                Add a row for the same MCP server consumed by both clients.

                Tomorrow you finish the exercises, run the quiz, and write an orchestration decision record.
                """
            ),
            tasks=(
                "Complete the four-row cross-SDK orchestration table.",
                "Name one MCP detail that differs between OpenAI and Claude clients.",
                "List any exercise still incomplete for Day 5.",
            ),
        ),
    ),
    lab="uv run python -m week_02_orchestration.lab --offline",
    checkpoint=(
        "Does `AgentDefinition.tools` restrict availability or pre-approve execution?",
        "What does the main Claude session gain from the `Agent` tool being in `allowed_tools`?",
        "Why is `allowed_tools` not an access-control list by itself?",
    ),
    deliverable="Updated Claude subagent definitions with tests proving tool restrictions, MCP wiring, and handler behavior.",
    sources=(SOURCES["claude_subagents"], SOURCES["claude_mcp"], SOURCES["claude_tools"], SOURCES["claude_permissions"], SOURCES["claude_tool_search"], SOURCES["claude_tools_ref"]),
)

DAY_5 = StudyDay(
    day=5,
    title="Integration and Week 2 review",
    focus="Prove both orchestration stacks offline, test MCP approvals, and record the design decision.",
    outcomes=(
        "Finish all Week 2 exercises with deterministic tests for orchestration and MCP.",
        "Explain what orchestration behavior requires live evaluation and how you would evaluate it.",
        "Produce a Week 2 decision record and pass the checkpoint quiz.",
    ),
    blocks=(
        StudyBlock(
            kind="Recall",
            title="Pattern and protocol retrieval",
            minutes=60,
            body=md(
                """
                Answer from memory: default OpenAI handoff tool name; how to keep a manager in control; what
                a Claude subagent returns to its parent; the MCP naming convention; the three roles in MCP;
                and the stdout rule for stdio servers. Check the official docs for the two answers you trust
                least.
                """
            ),
            tasks=(
                "Answer all six retrieval prompts in writing.",
                "Verify two answers in official documentation.",
                "Write one question you still want answered live.",
            ),
        ),
        StudyBlock(
            kind="Study",
            title="Testing and evaluating orchestration",
            minutes=90,
            body=md(
                """
                Read the OpenAI [testing guide](https://openai.github.io/openai-agents-python/testing/) recipes
                for tool workflows, approval/rejection, deriving a response from the request, inspecting model
                calls, and detecting workflow drift. Then review the Week 2 README and `RESEARCH.md` sections
                on orchestration and testing.

                Deterministic tests can prove routing plumbing, handoff ownership, nested tool execution,
                MCP transport, permission configuration, and approval propagation. They cannot prove the live
                model picks the right specialist, writes a faithful subagent prompt, or knows when to wait for
                background subagents. Build an evaluation plan with five golden prompts: expected specialist,
                expected tool calls, forbidden tool calls, expected ownership, and a quality rubric for the
                final answer.
                """
            ),
            tasks=(
                "List four orchestration contracts deterministic tests can prove.",
                "List three routing/judgment behaviors that need live evaluation.",
                "Draft five golden evaluation prompts with expected outcomes.",
            ),
        ),
        StudyBlock(
            kind="Walkthrough",
            title="Review tests, compare output, and MCP approval gap",
            minutes=90,
            body=md(
                """
                Read `week_02_orchestration/lab.py` (`compare`, offline/live entry points) and the tests you
                modified. Run `uv run python -m week_02_orchestration.lab --offline` and read the comparison.
                Then investigate the exercise on MCP approvals: OpenAI MCP servers can require approval for
                tool calls in supported configurations; Claude's `can_use_tool` and permission rules govern
                MCP tools not pre-approved. Write down the smallest design that makes one MCP tool
                approval-gated in each SDK without breaking the other tools.

                You do not need to ship that approval flow this week, but the design must name the
                interruption surface (OpenAI) or callback/hook (Claude) and the exact tool name.
                """
            ),
            tasks=(
                "Run the offline comparison and note any surprising line.",
                "Write the MCP approval design for both SDKs.",
                "Identify the test that would prove the approval gate stays closed on denial.",
            ),
        ),
        StudyBlock(
            kind="Build",
            title="Finish and verify Week 2 exercises",
            minutes=120,
            body=md(
                """
                Complete the remaining Week 2 README exercises: payments specialist, deeper subagent
                restriction, manager-vs-handoff variant, MCP approval design or implementation, and a short
                note on tool search. Run `uv run pytest week_02_orchestration/tests` and
                `uv run python -m week_02_orchestration.lab --offline`.

                If your route is configured, run the live handoff, MCP, and Claude paths once and record
                observations without exposing secrets. Clean any files created by live Claude runs in
                `sample_app/`; keep fixtures unchanged unless a test intentionally owns the change.
                """
            ),
            tasks=(
                "Complete or explicitly document each Week 2 exercise.",
                "Run the full Week 2 test file and offline lab.",
                "Optionally run live paths and record tool/routing behavior.",
                "Restore fixture files and check `git status`.",
            ),
        ),
        StudyBlock(
            kind="Lab",
            title="Week 2 quiz and final offline pass",
            minutes=60,
            body=md(
                """
                Run `uv run python -m week_02_orchestration.lab --quiz` and answer before checking
                explanations. Log every miss with the correct concept and the trap. Then run the offline lab
                one more time from a clean terminal.
                """
            ),
            tasks=(
                "Take the Week 2 quiz and log corrections.",
                "Run a final clean offline pass.",
                "Remove scratch files and confirm tests still pass.",
            ),
        ),
        StudyBlock(
            kind="Synthesis",
            title="Week 2 decision record and Week 3 bridge",
            minutes=60,
            body=md(
                """
                Write a 300-word orchestration decision record: one scenario, chosen pattern, why the
                alternative loses on ownership or context, MCP boundary, offline tests, and live evaluation
                gaps. Add one sentence on what you would change if the workflow became single-tenant vs
                multi-tenant.

                Preview Week 3: everything between "the model wants to act" and "the action is allowed to
                happen." Read the Week 3 learning objectives and skim `week_03_control_memory/openai_control.py`
                before stopping.
                """
            ),
            tasks=(
                "Write the 300-word Week 2 decision record.",
                "List two Week 3 controls you expect to need.",
                "Skim the Week 3 README and OpenAI control module.",
            ),
        ),
    ),
    lab="uv run python -m week_02_orchestration.lab --quiz",
    checkpoint=(
        "Which orchestration behavior is best tested with `ScriptedModel`, and which needs a live eval?",
        "What is the smallest approval gate for an MCP tool in each SDK?",
        "Why is `AgentDefinition.tools` a restriction while `allowed_tools` is pre-approval?",
    ),
    deliverable="Completed Week 2 extensions and tests, five golden evaluation prompts, quiz logged, and a 300-word orchestration decision record.",
    sources=(SOURCES["openai_testing"], SOURCES["openai_mcp"], SOURCES["claude_mcp"], SOURCES["claude_permissions"], SOURCES["claude_loop"]),
)

PLAN = WeekLessonPlan(
    week=2,
    summary=(
        "Start with ownership and context, then implement OpenAI handoffs and agents-as-tools, wire one shared "
        "stdio MCP server into both SDKs, and configure Claude subagents with restricted tool sets. The week ends "
        "with a decision record grounded in what deterministic tests prove and what live evaluations must check."
    ),
    weekly_project=(
        "Extend the Lumen triage workflow with a payments specialist in both runtimes, add a read-only MCP tool "
        "tested through a real client, and write a 300-word orchestration decision record."
    ),
    days=(DAY_1, DAY_2, DAY_3, DAY_4, DAY_5),
)
