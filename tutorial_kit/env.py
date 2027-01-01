"""Project-root discovery, .env loading, and friendly credential checks."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load a project-root .env once. Existing shell variables win (override=False).
load_dotenv(PROJECT_ROOT / ".env", override=False)

OPENROUTER_OPENAI_BASE_URL = "https://openrouter.ai/api/v1"
OPENROUTER_ANTHROPIC_BASE_URL = "https://openrouter.ai/api"
DEFAULT_OPENROUTER_MODEL = "deepseek/deepseek-v4.1-flash-1214"


class MissingCredentialError(RuntimeError):
    """Raised when a live demo is selected without usable provider credentials."""


def openai_model() -> str | None:
    """Optional explicit native OpenAI model override (ignored in OpenRouter mode)."""
    value = os.getenv("TUTORIAL_OPENAI_MODEL")
    return value.strip() if value and value.strip() else None


def claude_model() -> str | None:
    """Optional explicit native Claude model override (ignored in OpenRouter mode)."""
    value = os.getenv("TUTORIAL_CLAUDE_MODEL")
    return value.strip() if value and value.strip() else None


def openrouter_api_key() -> str | None:
    """Return the OpenRouter API key, or ``None`` when missing or blank."""
    value = os.getenv("OPENROUTER_API_KEY")
    return value.strip() if value and value.strip() else None


def openrouter_enabled() -> bool:
    """OpenRouter routing activates when ``OPENROUTER_API_KEY`` is non-empty."""
    return openrouter_api_key() is not None


def openrouter_model() -> str:
    """DeepSeek model used for both SDKs when routed through OpenRouter."""
    value = os.getenv("TUTORIAL_OPENROUTER_MODEL")
    return value.strip() if value and value.strip() else DEFAULT_OPENROUTER_MODEL


def has_openai_auth() -> bool:
    return bool(
        os.getenv("OPENAI_API_KEY")
        or os.getenv("OPENAI_BASE_URL")
        or openrouter_enabled()
    )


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
    return any(os.getenv(key) for key in keys) or openrouter_enabled()


def require_openai_auth() -> None:
    if not has_openai_auth():
        raise MissingCredentialError(
            "No OpenAI credentials found. Set OPENAI_API_KEY (or OPENROUTER_API_KEY "
            "to route through OpenRouter) in .env, or keep using the offline labs."
        )


def require_anthropic_auth() -> None:
    if not has_anthropic_auth():
        raise MissingCredentialError(
            "No Anthropic credentials found. Set ANTHROPIC_API_KEY, OPENROUTER_API_KEY "
            "(OpenRouter routing), or a supported cloud provider in .env, or keep using the offline labs."
        )
