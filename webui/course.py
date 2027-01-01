"""Course metadata, README/quiz loading, and provider status for the web UI."""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from tutorial_kit import env
from tutorial_kit.env import PROJECT_ROOT
from tutorial_kit.lesson_plan import WeekLessonPlan, validate_week_plan


@dataclass(frozen=True)
class WeekInfo:
    number: int
    theme: str
    kicker: str
    description: str
    highlights: tuple[str, ...]
    accent: str
    module: str
    folder: str

    @property
    def readme_path(self) -> Path:
        return PROJECT_ROOT / self.folder / "README.md"


WEEK_MODULES: dict[int, str] = {
    1: "week_01_foundations.lab",
    2: "week_02_orchestration.lab",
    3: "week_03_control_memory.lab",
    4: "week_04_production_capstone.lab",
}

WEEK_LESSONS: dict[int, str] = {
    1: "week_01_foundations.lesson_plan",
    2: "week_02_orchestration.lesson_plan",
    3: "week_03_control_memory.lesson_plan",
    4: "week_04_production_capstone.lesson_plan",
}

WEEKS: dict[int, WeekInfo] = {
    1: WeekInfo(
        number=1,
        theme="Foundations",
        kicker="Week 01 / The loop",
        description=(
            "Meet the two agent runtimes side by side. Build a first agent, watch tools execute, "
            "and constrain the answer with a typed output contract."
        ),
        highlights=(
            "OpenAI ScriptedModel + real Runner loop",
            "Claude query() + in-process MCP tools",
            "Pydantic structured output",
        ),
        accent="teal",
        module=WEEK_MODULES[1],
        folder="week_01_foundations",
    ),
    2: WeekInfo(
        number=2,
        theme="Tools, MCP & orchestration",
        kicker="Week 02 / The network",
        description=(
            "Move from one agent to a small team. Compare handoffs and agents-as-tools, "
            "connect a shared stdio MCP server, and give Claude bounded subagents."
        ),
        highlights=(
            "OpenAI handoffs vs. agents-as-tools",
            "Shared stdio MCP runbook server",
            "Claude subagents + restricted tool sets",
        ),
        accent="clay",
        module=WEEK_MODULES[2],
        folder="week_02_orchestration",
    ),
    3: WeekInfo(
        number=3,
        theme="Control, safety & memory",
        kicker="Week 03 / The guardrails",
        description=(
            "Put the agent on a leash without killing its usefulness: guardrails, human approvals, "
            "permission hooks, resumable run state, and conversation memory."
        ),
        highlights=(
            "Guardrails + resumable RunState",
            "Claude hooks and can_use_tool policy",
            "SQLiteSession + ClaudeSDKClient memory",
        ),
        accent="gold",
        module=WEEK_MODULES[3],
        folder="week_03_control_memory",
    ),
    4: WeekInfo(
        number=4,
        theme="Production & capstone",
        kicker="Week 04 / The incident",
        description=(
            "Run the full incident-review capstone with typed evidence, approval-gated side effects, "
            "guardrails, and a production-minded decision memo."
        ),
        highlights=(
            "Fixture-driven incident analysis",
            "Approval-gated restart + TriageReport",
            "Offline determinism, live evaluation",
        ),
        accent="clay",
        module=WEEK_MODULES[4],
        folder="week_04_production_capstone",
    ),
}


def get_week(number: int) -> WeekInfo | None:
    return WEEKS.get(number)


def load_readme(number: int) -> str:
    week = WEEKS[number]
    return week.readme_path.read_text(encoding="utf-8")


def load_lesson_plan(number: int) -> WeekLessonPlan:
    """Import and validate the five-day study plan for a week."""
    module = importlib.import_module(WEEK_LESSONS[number])
    plan = getattr(module, "PLAN", None)
    if not isinstance(plan, WeekLessonPlan):
        raise TypeError(f"{WEEK_LESSONS[number]} does not expose a WeekLessonPlan as PLAN")
    if plan.week != number:
        raise ValueError(f"{WEEK_LESSONS[number]} declares week {plan.week}, expected {number}")
    validate_week_plan(plan)
    return plan


def load_research() -> str:
    return (PROJECT_ROOT / "RESEARCH.md").read_text(encoding="utf-8")


def load_quiz(number: int) -> list[dict[str, Any]]:
    module = importlib.import_module(WEEK_MODULES[number])
    quiz = getattr(module, "QUIZ", None)
    if not isinstance(quiz, list):
        raise TypeError(f"{WEEK_MODULES[number]} does not expose a QUIZ list")
    return quiz


def provider_snapshot() -> dict[str, Any]:
    """Return non-secret provider status for the UI chrome."""
    if env.openrouter_enabled():
        return {
            "live": True,
            "mode": "OpenRouter · DeepSeek",
            "detail": env.openrouter_model(),
            "tone": "teal",
        }
    openai = env.has_openai_auth()
    anthropic = env.has_anthropic_auth()
    if openai or anthropic:
        providers = []
        if openai:
            providers.append("OpenAI")
        if anthropic:
            providers.append("Anthropic")
        detail = env.openai_model() or env.claude_model() or "SDK defaults"
        return {
            "live": True,
            "mode": "Native credentials",
            "detail": f"{' + '.join(providers)} — {detail}",
            "tone": "clay",
        }
    return {
        "live": False,
        "mode": "Offline only",
        "detail": "Add OPENROUTER_API_KEY to .env for live runs",
        "tone": "muted",
    }
