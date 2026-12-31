"""Small, dependency-free terminal helpers used by every weekly lab."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

WIDTH = 78


def section(title: str) -> None:
    print(f"\n{'=' * WIDTH}\n{title}\n{'=' * WIDTH}")


def rule(title: str) -> None:
    print(f"\n--- {title} " + "-" * max(1, WIDTH - len(title) - 5))


def info(message: str) -> None:
    print(f"[info] {message}")


def ok(message: str) -> None:
    print(f"[ok]   {message}")


def warn(message: str) -> None:
    print(f"[warn] {message}")


def ask(prompt: str, default: str = "") -> str:
    """Read a line, returning *default* on EOF or Ctrl+C (useful for pipes and tests)."""
    try:
        value = input(prompt)
    except (EOFError, KeyboardInterrupt):
        print()
        return default
    return value if value != "" else default


def confirm(prompt: str, *, default: bool = False) -> bool:
    suffix = "[Y/n]" if default else "[y/N]"
    answer = ask(f"{prompt} {suffix} ").strip().lower()
    if not answer:
        return default
    return answer in {"y", "yes"}


def pause(prompt: str = "Press Enter to continue...") -> None:
    ask(prompt)


def interactive_menu(
    title: str,
    items: list[tuple[str, Callable[[], Any]]],
    *,
    exit_label: str = "Exit",
) -> None:
    """Loop a numbered menu until the learner chooses Exit (0)."""
    while True:
        section(title)
        for index, (label, _) in enumerate(items, start=1):
            print(f"  {index}. {label}")
        print(f"  0. {exit_label}")
        choice = ask("\nSelect a number: ").strip().lower()
        if choice in {"0", "q", "quit", "exit"}:
            print("Bye.")
            return
        if choice.isdigit() and 1 <= int(choice) <= len(items):
            label, action = items[int(choice) - 1]
            rule(label)
            try:
                action()
            except Exception as exc:  # keep the menu alive after a learner experiment
                warn(f"{type(exc).__name__}: {exc}")
            pause()
        else:
            warn("Choose one of the numbers shown.")


def run_quiz(questions: list[dict[str, Any]]) -> int:
    """Ask multiple-choice questions; returns the number of correct answers."""
    score = 0
    for number, item in enumerate(questions, start=1):
        section(f"Question {number}/{len(questions)}: {item['question']}")
        for letter, text in item["options"].items():
            print(f"  {letter}. {text}")
        answer = ask("Answer: ").strip().upper()
        if answer == item["answer"].upper():
            score += 1
            ok("Correct.")
        else:
            warn(f"Not quite. Correct answer: {item['answer']}")
        print(f"       {item['explanation']}")
    print(f"\nScore: {score}/{len(questions)}")
    return score
