"""Shared data model and validation for the web UI's five-day lesson plans."""

from __future__ import annotations

from dataclasses import dataclass
from textwrap import dedent

DAYS_PER_WEEK = 5
HOURS_PER_DAY = 8
MINUTES_PER_HOUR = 60
MINUTES_PER_DAY = HOURS_PER_DAY * MINUTES_PER_HOUR

BLOCK_KINDS = ("Recall", "Study", "Walkthrough", "Build", "Lab", "Synthesis")


def md(text: str) -> str:
    """Normalize an indented triple-quoted Markdown block."""
    return dedent(text).strip()


@dataclass(frozen=True)
class LessonSource:
    label: str
    url: str


@dataclass(frozen=True)
class StudyBlock:
    kind: str
    title: str
    minutes: int
    body: str
    tasks: tuple[str, ...] = ()


@dataclass(frozen=True)
class StudyDay:
    day: int
    title: str
    focus: str
    outcomes: tuple[str, ...]
    blocks: tuple[StudyBlock, ...]
    lab: str
    checkpoint: tuple[str, ...]
    deliverable: str
    sources: tuple[LessonSource, ...]

    @property
    def total_minutes(self) -> int:
        return sum(block.minutes for block in self.blocks)

    @property
    def total_hours(self) -> float:
        return self.total_minutes / MINUTES_PER_HOUR

    def schedule(self) -> tuple[tuple[int, int, StudyBlock], ...]:
        """Return ``(start_minute, end_minute, block)`` rows in study order."""
        elapsed = 0
        rows: list[tuple[int, int, StudyBlock]] = []
        for block in self.blocks:
            start = elapsed
            elapsed += block.minutes
            rows.append((start, elapsed, block))
        return tuple(rows)


@dataclass(frozen=True)
class WeekLessonPlan:
    week: int
    summary: str
    weekly_project: str
    days: tuple[StudyDay, ...]

    @property
    def total_minutes(self) -> int:
        return sum(day.total_minutes for day in self.days)

    @property
    def total_hours(self) -> float:
        return self.total_minutes / MINUTES_PER_HOUR


def format_clock(minutes: int) -> str:
    """Format minutes since midnight as ``HH:MM`` for the study-day timeline."""
    if minutes < 0:
        raise ValueError("minutes must be non-negative")
    hours, remainder = divmod(minutes, MINUTES_PER_HOUR)
    return f"{hours:02d}:{remainder:02d}"


def validate_week_plan(plan: WeekLessonPlan) -> None:
    """Raise ``ValueError`` when a plan would render an invalid study day."""
    if plan.week not in (1, 2, 3, 4):
        raise ValueError(f"unexpected week number: {plan.week}")
    if len(plan.days) != DAYS_PER_WEEK:
        raise ValueError(f"week {plan.week}: expected {DAYS_PER_WEEK} days, got {len(plan.days)}")
    if not plan.summary.strip() or not plan.weekly_project.strip():
        raise ValueError(f"week {plan.week}: summary and weekly_project are required")
    for expected_day, day in enumerate(plan.days, start=1):
        prefix = f"week {plan.week} day {expected_day}"
        if day.day != expected_day:
            raise ValueError(f"{prefix}: day number is {day.day}")
        if not day.title.strip() or not day.focus.strip():
            raise ValueError(f"{prefix}: title and focus are required")
        if len(day.outcomes) < 2:
            raise ValueError(f"{prefix}: at least two outcomes are required")
        if day.total_minutes != MINUTES_PER_DAY:
            raise ValueError(f"{prefix}: blocks total {day.total_minutes} minutes, expected {MINUTES_PER_DAY}")
        if len(day.blocks) < 4:
            raise ValueError(f"{prefix}: at least four study blocks are required")
        for block in day.blocks:
            if block.kind not in BLOCK_KINDS:
                raise ValueError(f"{prefix}: unsupported block kind {block.kind!r}")
            if block.minutes <= 0:
                raise ValueError(f"{prefix}: block {block.title!r} must have positive minutes")
            if not block.title.strip() or not block.body.strip():
                raise ValueError(f"{prefix}: every block needs a title and body")
        if not day.lab.strip() or not day.deliverable.strip():
            raise ValueError(f"{prefix}: lab and deliverable are required")
        if len(day.checkpoint) < 2:
            raise ValueError(f"{prefix}: at least two checkpoint questions are required")
        if not day.sources:
            raise ValueError(f"{prefix}: at least one source is required")
        for source in day.sources:
            if not source.label.strip() or not source.url.startswith("https://"):
                raise ValueError(f"{prefix}: source {source!r} needs a label and an https URL")
