"""Offline tests for OpenRouter DeepSeek routing across both SDKs."""

from __future__ import annotations

import os

import pytest
from agents import OpenAIChatCompletionsModel

from tutorial_kit import env, providers
from week_01_foundations import claude_basics
from week_02_orchestration import claude_orchestration
from week_03_control_memory import claude_control
from week_04_production_capstone import claude_capstone

PROVIDER_ENV_VARS = (
    "OPENROUTER_API_KEY",
    "TUTORIAL_OPENROUTER_MODEL",
    "OPENAI_API_KEY",
    "OPENAI_BASE_URL",
    "TUTORIAL_OPENAI_MODEL",
    "ANTHROPIC_API_KEY",
    "ANTHROPIC_AUTH_TOKEN",
    "ANTHROPIC_BASE_URL",
    "TUTORIAL_CLAUDE_MODEL",
    "CLAUDE_CODE_USE_BEDROCK",
    "CLAUDE_CODE_USE_ANTHROPIC_AWS",
    "CLAUDE_CODE_USE_VERTEX",
    "CLAUDE_CODE_USE_FOUNDRY",
)


@pytest.fixture
def clean_provider_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in PROVIDER_ENV_VARS:
        monkeypatch.delenv(key, raising=False)


def test_openrouter_key_enables_both_sdks_and_configures_chat_completions(
    clean_provider_env: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-key")

    assert env.openrouter_enabled()
    assert env.has_openai_auth()
    assert env.has_anthropic_auth()

    model = providers.openai_live_model()
    assert isinstance(model, OpenAIChatCompletionsModel)
    assert model.model == env.DEFAULT_OPENROUTER_MODEL == "deepseek/deepseek-v4.1-flash-1214"
    assert str(model._client.base_url).rstrip("/") == env.OPENROUTER_OPENAI_BASE_URL
    assert model._client.api_key == "sk-or-test-key"
    assert providers.openai_tracing_disabled()


def test_openrouter_claude_env_uses_anthropic_skin_without_mutating_process_env(
    clean_provider_env: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-key")
    before = dict(os.environ)

    overrides = providers.claude_env()
    assert overrides["ANTHROPIC_BASE_URL"] == "https://openrouter.ai/api"
    assert overrides["ANTHROPIC_AUTH_TOKEN"] == "sk-or-test-key"
    assert overrides["ANTHROPIC_API_KEY"] == ""
    for key in (
        "ANTHROPIC_DEFAULT_FABLE_MODEL",
        "ANTHROPIC_DEFAULT_OPUS_MODEL",
        "ANTHROPIC_DEFAULT_SONNET_MODEL",
        "ANTHROPIC_DEFAULT_HAIKU_MODEL",
        "CLAUDE_CODE_SUBAGENT_MODEL",
    ):
        assert overrides[key] == env.DEFAULT_OPENROUTER_MODEL
    assert providers.claude_live_model() == env.DEFAULT_OPENROUTER_MODEL

    # Credentials are scoped to the CLI subprocess env, not leaked into the parent process.
    assert dict(os.environ) == before


def test_openrouter_model_override_applies_to_both_sdks(
    clean_provider_env: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-key")
    monkeypatch.setenv("TUTORIAL_OPENROUTER_MODEL", "deepseek/test-override")

    model = providers.openai_live_model()
    assert isinstance(model, OpenAIChatCompletionsModel)
    assert model.model == "deepseek/test-override"
    assert providers.claude_live_model() == "deepseek/test-override"
    overrides = providers.claude_env()
    assert overrides["ANTHROPIC_DEFAULT_SONNET_MODEL"] == "deepseek/test-override"
    assert overrides["CLAUDE_CODE_SUBAGENT_MODEL"] == "deepseek/test-override"


def test_openrouter_takes_precedence_over_native_credentials(
    clean_provider_env: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "native-openai")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "native-anthropic")
    monkeypatch.setenv("TUTORIAL_OPENAI_MODEL", "gpt-native")
    monkeypatch.setenv("TUTORIAL_CLAUDE_MODEL", "claude-native")
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-key")

    model = providers.openai_live_model()
    assert isinstance(model, OpenAIChatCompletionsModel)
    assert model.model == env.DEFAULT_OPENROUTER_MODEL
    assert providers.claude_live_model() == env.DEFAULT_OPENROUTER_MODEL
    assert providers.claude_env()["ANTHROPIC_API_KEY"] == ""


def test_native_mode_is_unchanged_without_openrouter_key(
    clean_provider_env: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "native-openai")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "native-anthropic")
    monkeypatch.setenv("TUTORIAL_OPENAI_MODEL", "gpt-native")
    monkeypatch.setenv("TUTORIAL_CLAUDE_MODEL", "claude-native")

    assert not env.openrouter_enabled()
    assert env.has_openai_auth()
    assert env.has_anthropic_auth()
    assert providers.openai_live_model() == "gpt-native"
    assert providers.claude_live_model() == "claude-native"
    assert providers.claude_env() == {}
    assert not providers.openai_tracing_disabled()


def test_blank_openrouter_key_does_not_enable_routing(
    clean_provider_env: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "   ")

    assert not env.openrouter_enabled()
    assert not env.has_openai_auth()
    assert not env.has_anthropic_auth()
    assert providers.claude_env() == {}
    with pytest.raises(env.MissingCredentialError):
        env.require_openai_auth()


def test_all_claude_build_options_receive_openrouter_env_and_model(
    clean_provider_env: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-key")
    expected_model = env.DEFAULT_OPENROUTER_MODEL
    expected_env = providers.claude_env()

    builders = (
        claude_basics.build_options,
        claude_orchestration.build_options,
        claude_control.build_options,
        claude_capstone.build_options,
    )
    for build_options in builders:
        options = build_options(model=providers.claude_live_model())
        assert options.model == expected_model
        assert options.env == expected_env
