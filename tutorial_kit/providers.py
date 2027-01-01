"""Live provider routing: native SDK providers or OpenRouter DeepSeek.

OpenRouter mode is enabled by a non-empty ``OPENROUTER_API_KEY`` and takes
precedence over native OpenAI/Anthropic credentials for live demos:

- OpenAI Agents SDK -> OpenRouter's OpenAI-compatible Chat Completions API
  (``OpenAIChatCompletionsModel`` + ``AsyncOpenAI``).
- Claude Agent SDK -> OpenRouter's Anthropic-compatible endpoint
  (``https://openrouter.ai/api``) via subprocess-only environment overrides.

Offline paths never call these helpers for network access and remain key-free.
"""

from __future__ import annotations

from typing import Any

from . import env


def openrouter_enabled() -> bool:
    """Return True when OpenRouter routing should handle live calls."""
    return env.openrouter_enabled()


def _build_openrouter_chat_model() -> Any:
    # Imported lazily so offline/Claude-only paths do not pay the Agents SDK import cost.
    from agents import OpenAIChatCompletionsModel
    from openai import AsyncOpenAI

    client = AsyncOpenAI(
        api_key=env.openrouter_api_key(),
        base_url=env.OPENROUTER_OPENAI_BASE_URL,
        default_headers={"X-Title": "OpenAI-Claude-Framework-Tutorial"},
    )
    return OpenAIChatCompletionsModel(
        model=env.openrouter_model(),
        openai_client=client,
    )


def openai_live_model() -> Any:
    """Return the OpenAI Agents SDK model for live demos.

    In OpenRouter mode this is a configured ``OpenAIChatCompletionsModel`` using
    DeepSeek; otherwise it preserves the native ``TUTORIAL_OPENAI_MODEL`` string
    (or ``None`` for the SDK default).
    """
    if env.openrouter_enabled():
        return _build_openrouter_chat_model()
    return env.openai_model()


def claude_live_model() -> str | None:
    """Return the Claude model for live demos.

    In OpenRouter mode both the main model and Claude Code's role/subagent model
    variables use the configured DeepSeek OpenRouter model.
    """
    if env.openrouter_enabled():
        return env.openrouter_model()
    return env.claude_model()


def claude_env() -> dict[str, str]:
    """Return subprocess env overrides for Claude Agent SDK in OpenRouter mode.

    Follows OpenRouter's Anthropic Agent SDK guide: the Anthropic-compatible base
    URL is ``https://openrouter.ai/api`` (no ``/v1``), the OpenRouter key goes in
    ``ANTHROPIC_AUTH_TOKEN``, and ``ANTHROPIC_API_KEY`` must be explicitly empty
    so the Claude Code CLI does not fall back to native Anthropic auth.
    """
    key = env.openrouter_api_key()
    if not key:
        return {}
    model = env.openrouter_model()
    return {
        "ANTHROPIC_BASE_URL": env.OPENROUTER_ANTHROPIC_BASE_URL,
        "ANTHROPIC_AUTH_TOKEN": key,
        "ANTHROPIC_API_KEY": "",
        "ANTHROPIC_DEFAULT_FABLE_MODEL": model,
        "ANTHROPIC_DEFAULT_OPUS_MODEL": model,
        "ANTHROPIC_DEFAULT_SONNET_MODEL": model,
        "ANTHROPIC_DEFAULT_HAIKU_MODEL": model,
        "CLAUDE_CODE_SUBAGENT_MODEL": model,
    }


def openai_tracing_disabled() -> bool:
    """Disable OpenAI-native trace export when live calls go through OpenRouter."""
    return env.openrouter_enabled()
