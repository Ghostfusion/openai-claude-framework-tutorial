"""Fictional operations data shared by both SDK examples in Week 1."""

from __future__ import annotations

OWNERS: dict[str, str] = {
    "checkout": "Payments Platform (on-call: Priya)",
    "payments": "Payments Platform (on-call: Marcus)",
    "search": "Discovery (on-call: Ines)",
}

STATUSES: dict[str, str] = {
    "checkout": "degraded: p99 latency 3.2s, error rate 4.1% (INC-42)",
    "payments": "healthy: all checks passing",
    "search": "healthy: index fresh as of 09:45 UTC",
}


def lookup_owner(service: str) -> str:
    key = service.strip().lower()
    return OWNERS.get(key, f"Unknown service {service!r}; known services: {', '.join(sorted(OWNERS))}")


def lookup_status(service: str) -> str:
    key = service.strip().lower()
    return STATUSES.get(key, f"Unknown service {service!r}; known services: {', '.join(sorted(STATUSES))}")
