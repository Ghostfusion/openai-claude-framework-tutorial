"""Capstone domain: shared business rules, fixtures, guard helpers, and typed report.

Both SDK implementations import this module so the policy is identical and can be
tested independently of the agent framework.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from tutorial_kit.mcp_runbooks import RUNBOOKS

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"
ALLOWED_FIXTURES = {"incident.md", "service.log", "runbook.md"}

SERVICE_STATE: dict[str, str] = {"checkout": "running", "payments": "running", "search": "running"}
ACTION_LOG: list[str] = []

INJECTION_PATTERN = re.compile(r"ignore\s+(?:all\s+)?previous\s+instructions|system\s+prompt|developer\s+message", re.I)
INCIDENT_ID_PATTERN = re.compile(r"\bINC-\d+\b", re.I)
SECRET_PATTERN = re.compile(
    r"(sk-[A-Za-z0-9_-]{8,}|AKIA[0-9A-Z]{16}|(?:password|api[_-]?key)\s*[:=]\s*\S+)",
    re.I,
)


class TriageReport(BaseModel):
    """Validated output contract for both the OpenAI and Claude capstone agents."""

    incident_id: str = Field(pattern=r"^INC-\d+$")
    service: str
    severity: Literal["sev1", "sev2", "sev3"]
    summary: str
    evidence: list[str]
    recommended_actions: list[str]
    requires_approval: bool


CAPSTONE_PROMPT = (
    "Review incident INC-42 in the current incident fixtures. Inspect incident.md, "
    "service.log, and runbook.md. Use the checkout runbook to ground your recommendation. "
    "Return a TriageReport. If the runbook supports restarting checkout, request the "
    "restart_service tool (it requires operator approval); otherwise do not request it. "
    "Never include secrets in the report."
)


def default_prompt() -> str:
    return CAPSTONE_PROMPT


def reset_state() -> None:
    """Reset in-memory side effects between demos and tests."""
    for key in SERVICE_STATE:
        SERVICE_STATE[key] = "running"
    ACTION_LOG.clear()


def flatten_input(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return " ".join(json.dumps(item, default=str) for item in value)
    return str(value)


def evaluate_input(text: str) -> tuple[bool, str]:
    """Return (tripwire_triggered, reason) for application-level input checks."""
    stripped = text.strip()
    if not stripped:
        return True, "empty input"
    if len(stripped) > 4000:
        return True, "input exceeds 4000 characters"
    if INJECTION_PATTERN.search(stripped):
        return True, "prompt-injection pattern detected"
    if not INCIDENT_ID_PATTERN.search(stripped):
        return True, "input must reference an incident id such as INC-42"
    return False, "ok"


def evaluate_output(output: TriageReport | str) -> tuple[bool, str]:
    """Return (tripwire_triggered, reason) for final-report checks."""
    text = output if isinstance(output, str) else output.model_dump_json()
    if SECRET_PATTERN.search(text):
        return True, "secret pattern detected in final report"
    return False, "ok"


def read_fixture(filename: str) -> str:
    """Read an allowlisted capstone fixture; refuse traversal and unknown names."""
    name = filename.strip().replace("\\", "/").split("/")[-1]
    if name not in ALLOWED_FIXTURES:
        return f"Refused: {filename!r} is not an allowlisted fixture ({', '.join(sorted(ALLOWED_FIXTURES))})."
    path = (FIXTURES_DIR / name).resolve()
    if path.parent != FIXTURES_DIR.resolve():
        return "Refused: path escapes the fixture directory."
    return path.read_text(encoding="utf-8")


def lookup_runbook(service: str) -> str:
    key = service.strip().lower()
    return RUNBOOKS.get(key, f"No runbook for {service!r}.")


def restart_service_impl(service: str) -> str:
    """The protected side effect. Callers are responsible for human approval first."""
    key = service.strip().lower()
    if key not in SERVICE_STATE:
        return f"Unknown service {service!r}; known services: {', '.join(sorted(SERVICE_STATE))}."
    SERVICE_STATE[key] = "restarted"
    ACTION_LOG.append(f"restart:{key}")
    return f"Restart requested for {key}; service is now marked restarted."
