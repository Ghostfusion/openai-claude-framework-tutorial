"""Project-root discovery, .env loading, and friendly credential checks."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load a project-root .env once. Existing shell variables win (override=False).
load_dotenv(PROJECT_ROOT / ".env", override=False)


class MissingCredentialError(RuntimeError):
    """Raised when a live demo is selected without usable provider credentials."""


def openai_model() -> str | None:
    """Optional explicit model override for OpenAI live demos."""
    return os.getenv("TUTORIAL_OPENAI_MODEL") or None


def claude_model() -> str | None:
    """Optional explicit model override for Claude live demos."""
    return os.getenv("TUTORIAL_CLAUDE_MODEL") or None


def has_openai_auth() -> bool:
    return bool(os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_BASE_URL"))


def has_anthropic_auth() -> bool:
    # The Claude Agent SDK also supports Amazon Bedrock, Claude Platform on AWS,
    # Google Cloud Agent Platform (Vertex), Microsoft Foundry, and gateways.
    keys = (
        "ANTHROPIC_API_KEY",
        "ANTHROPIC_AUTH_TOKEN",
        "ANTHROPIC_BASE_URL",
        "CLAUDE_CODE_USE_BEDROCK",
        "CLAUDE_CODE_USE_ANTHROPIC_AWS",
        "CLAUDE_CODE_USE_VERTEX",
        "CLAUDE_CODE_USE_FOUNDRY",
    )
    return any(os.getenv(key) for key in keys)


def require_openai_auth() -> None:
    if not has_openai_auth():
        raise MissingCredentialError(
            "OPENAI_API_KEY is not set. Copy .env.example to .env and add a key, "
            "or keep using the offline labs (they need no credentials)."
        )


def require_anthropic_auth() -> None:
    if not has_anthropic_auth():
        raise MissingCredentialError(
            "No Anthropic credentials found. Set ANTHROPIC_API_KEY (or configure a "
            "supported cloud provider) in .env, or keep using the offline labs."
        )
