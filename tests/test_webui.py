"""Offline tests for the NiceGUI web UI backend helpers."""

from __future__ import annotations

import asyncio

import pytest

from tutorial_kit import env
from webui import course
from webui.runner import LabRunner, OutputSplitter, clean_prompt

PROVIDER_ENV_VARS = (
    "OPENROUTER_API_KEY",
    "OPENAI_API_KEY",
    "OPENAI_BASE_URL",
    "ANTHROPIC_API_KEY",
    "ANTHROPIC_AUTH_TOKEN",
    "ANTHROPIC_BASE_URL",
    "CLAUDE_CODE_USE_BEDROCK",
    "CLAUDE_CODE_USE_ANTHROPIC_AWS",
    "CLAUDE_CODE_USE_VERTEX",
    "CLAUDE_CODE_USE_FOUNDRY",
)


@pytest.fixture
def clean_provider_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in PROVIDER_ENV_VARS:
        monkeypatch.delenv(key, raising=False)


def test_output_splitter_separates_lines_and_prompts() -> None:
    splitter = OutputSplitter()
    assert splitter.feed("first line\nsecond line") == [
        ("line", "first line"),
    ]
    assert splitter.feed("\nApprove? [y/N] ") == [
        ("line", "second line"),
        ("prompt", "Approve? [y/N]"),
    ]
    assert clean_prompt("Approve? [y/N]") == "Approve?"
    assert splitter.feed("after approval\n") == [("line", "after approval")]


def test_output_splitter_detects_prompt_across_chunks() -> None:
    splitter = OutputSplitter()
    assert splitter.feed("Allow tool? [y/") == []
    assert splitter.feed("N] ") == [("prompt", "Allow tool? [y/N]")]
    assert splitter.feed("tail without newline") == []
    assert splitter.flush() == [("line", "tail without newline")]


def test_output_splitter_handles_windows_line_endings() -> None:
    splitter = OutputSplitter()
    assert splitter.feed("one\r\ntwo\r\n") == [("line", "one"), ("line", "two")]


def test_lab_runner_streams_offline_week_1_without_prompts() -> None:
    lines: list[str] = []
    prompts: list[str] = []

    async def on_prompt(prompt: str) -> bool:
        prompts.append(prompt)
        return False

    runner = LabRunner(1, "offline", on_line=lines.append, on_prompt=on_prompt)
    exit_code = asyncio.run(runner.run())

    text = "\n".join(lines)
    assert exit_code == 0
    assert "Checkout is degraded" in text
    assert "in-process tool reply" in text
    assert prompts == []


def test_course_metadata_and_quizzes_are_complete() -> None:
    assert sorted(course.WEEKS) == [1, 2, 3, 4]
    for number, info in course.WEEKS.items():
        assert info.readme_path.exists(), info.readme_path
        quiz = course.load_quiz(number)
        assert len(quiz) == 5
        for item in quiz:
            assert item["answer"] in item["options"]
            assert item["explanation"]


def test_provider_snapshot_reports_openrouter_without_exposing_key(
    clean_provider_env: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test-secret")
    snapshot = course.provider_snapshot()

    assert snapshot["live"] is True
    assert snapshot["mode"] == "OpenRouter · DeepSeek"
    assert snapshot["detail"] == env.DEFAULT_OPENROUTER_MODEL
    assert "sk-or-test-secret" not in repr(snapshot)


def test_provider_snapshot_offline_without_credentials(clean_provider_env: None) -> None:
    snapshot = course.provider_snapshot()

    assert snapshot["live"] is False
    assert snapshot["mode"] == "Offline only"
