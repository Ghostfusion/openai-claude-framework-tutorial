"""NiceGUI browser UI for the OpenAI Agents SDK × Claude Agent SDK tutorial."""

from __future__ import annotations

import os
import time
from contextlib import contextmanager
from functools import partial
from typing import Any

from nicegui import ui

from tutorial_kit.lesson_plan import StudyDay, format_clock
from webui import course, theme
from webui.runner import LabRunner, Mode

APP_NAME = "Agent Field Manual"
TAGLINE = "OpenAI Agents SDK × Claude Agent SDK"


def _line_class(line: str) -> str:
    stripped = line.strip()
    if not stripped:
        return "log-dim"
    if set(stripped) == {"="} and len(stripped) >= 8:
        return "log-dim"
    if stripped.startswith("[ok]"):
        return "log-ok"
    if stripped.startswith("[info]"):
        return "log-info"
    if stripped.startswith("[warn]"):
        return "log-warn"
    if stripped.startswith(("[error]", "Traceback (most recent call last)", "openai.", "RuntimeError:", "ResultError:")):
        return "log-error"
    if stripped.startswith(("[approval]", "[operator]")):
        return "log-approval"
    if stripped.startswith(("[tool call]", "[tool result]")):
        return "log-tool"
    if stripped.startswith("Claude:"):
        return "log-claude"
    if stripped.startswith(("--- ", "Score:", "Question ", "====")):
        return "log-section"
    return "log-default"


def _chip(text: str, tone: str = "") -> None:
    with ui.element("span").classes(f"chip {tone}".strip()):
        ui.label(text)


def _nav_link(target: str, number: str, title: str, subtitle: str, active: bool) -> None:
    classes = "nav-link active" if active else "nav-link"
    with ui.link(target=target).classes(classes):
        ui.label(number).classes("nav-num")
        with ui.element("div").classes("nav-copy"):
            ui.label(title).classes("nav-title")
            ui.label(subtitle).classes("nav-sub")


def _sidebar(active: str) -> None:
    snapshot = course.provider_snapshot()
    with ui.element("aside").classes("sidebar"):
        with ui.element("div").classes("brand"):
            with ui.element("div").classes("brand-mark"):
                ui.label("A×C")
            with ui.element("div").classes("brand-copy"):
                ui.label(APP_NAME).classes("brand-name")
                ui.label("Four-week agent lab").classes("brand-sub")
        with ui.element("div").classes("nav-section-label"):
            ui.label("Field manual")
        with ui.element("nav").classes("nav-list"):
            _nav_link("/", "00", "Overview", "Course map", active == "home")
            for number, info in course.WEEKS.items():
                subtitle = info.kicker.split("/")[-1].strip()
                _nav_link(f"/week/{number}", f"{number:02d}", info.theme, subtitle, active == f"week{number}")
            _nav_link("/research", "R", "Research dossier", "Sources & comparison", active == "research")
        ui.element("div").classes("sidebar-spacer")
        with ui.element("div").classes("status-card"):
            with ui.element("div").classes("status-top"):
                ui.element("div").classes(f"status-dot {'live' if snapshot['live'] else ''}")
                with ui.element("div").classes("status-label"):
                    ui.label(snapshot["mode"])
            with ui.element("div").classes("status-detail"):
                ui.label(snapshot["detail"])
        with ui.element("div").classes("sidebar-note"):
            ui.label("Local only · 127.0.0.1:8080")


def _footer() -> None:
    with ui.element("footer").classes("footer-note reveal-3"):
        ui.label(f"{APP_NAME} · {TAGLINE}")
        ui.label("Offline first · Live when ready")


@contextmanager
def _shell(active: str) -> Any:
    ui.add_head_html(theme.HEAD_HTML)
    ui.dark_mode(True)
    with ui.element("div").classes("app-shell"):
        _sidebar(active)
        with ui.element("main").classes("main"):
            with ui.element("div").classes("main-inner"):
                yield
            _footer()


def _not_found() -> None:
    with ui.element("section").classes("reveal-1"):
        with ui.element("div").classes("eyebrow"):
            ui.label("404 / Off the map")
        with ui.element("h1").classes("page-title"):
            ui.html("That week is <em>not here.</em>", sanitize=False)
        ui.label("Choose one of the four weeks from the field manual.").classes("lede")
        ui.link("Back to overview", target="/").classes("btn-outline").style("margin-top: 18px")


@ui.page("/")
def home_page() -> None:
    snapshot = course.provider_snapshot()
    with _shell("home"):
        with ui.element("section").classes("hero-grid reveal-1"):
            with ui.element("div").classes("hero-copy"):
                with ui.element("div").classes("eyebrow"):
                    ui.label(TAGLINE)
                with ui.element("h1").classes("page-title"):
                    ui.html("Two agent runtimes.<br><em>One field manual.</em>", sanitize=False)
                with ui.element("p").classes("lede"):
                    ui.label(
                        "A four-week, hands-on comparison of the OpenAI Agents SDK and the Claude Agent SDK. "
                        "Start with deterministic offline labs, then run live models and watch where each runtime "
                        "puts the loop, the tools, and the guardrails."
                    )
                with ui.element("div").classes("chip-row"):
                    _chip("4 weeks", "teal")
                    _chip("20 study days · 160 h", "gold")
                    _chip("Offline first", "gold")
                    _chip("OpenRouter live" if snapshot["live"] else "Add a key for live", "clay")
            with ui.element("div").classes("hero-aside"):
                with ui.element("div").classes("hero-note"):
                    ui.html(
                        "<strong>Start with Week 01.</strong> Offline runs need no keys and execute in a deterministic "
                        "scripted loop. Live runs use your configured route and pause for approvals in a dialog.",
                        sanitize=False,
                    )
                with ui.element("div").classes("chip-row"):
                    _chip("In-process Runner", "")
                    _chip("Claude Code CLI", "")
                    _chip("MCP shared wire", "")
        with ui.element("section").classes("status-grid reveal-2"):
            for label, value, detail in (
                ("OpenAI runtime", "Runner in Python", "Calls the model, executes local tools, follows handoffs."),
                ("Claude runtime", "Claude Code CLI", "The SDK supervises the bundled CLI over stdio."),
                ("Live route", snapshot["mode"], snapshot["detail"]),
            ):
                with ui.element("div").classes("status-tile"):
                    ui.label(label).classes("tile-label")
                    ui.label(value).classes("tile-value")
                    ui.label(detail).classes("tile-detail")
        with ui.element("section").classes("reveal-2"):
            with ui.element("div").classes("section-head"):
                ui.label("The route").classes("section-kicker")
                ui.label("Field manual").classes("section-title")
            ui.element("div").style("height: 18px")
            with ui.element("div").classes("week-grid"):
                for info in course.WEEKS.values():
                    with ui.link(target=f"/week/{info.number}").classes(f"week-card accent-{info.accent}"):
                        with ui.element("div").classes("week-card-top"):
                            ui.label(f"{info.number:02d}").classes("week-card-num")
                            ui.label("↗").classes("week-card-arrow")
                        ui.label(info.kicker).classes("week-card-kicker")
                        with ui.element("h3").classes("week-card-title"):
                            ui.label(info.theme)
                        with ui.element("p").classes("week-card-desc"):
                            ui.label(info.description)
                        with ui.element("div").classes("week-card-list"):
                            for highlight in info.highlights:
                                with ui.element("div").classes("week-card-list-item"):
                                    ui.label(highlight)
        with ui.element("section").classes("reveal-3"):
            with ui.element("div").classes("section-head"):
                ui.label("How to use it").classes("section-kicker")
                ui.label("Run, read, check").classes("section-title")
            ui.element("div").style("height: 16px")
            with ui.element("div").classes("status-grid"):
                for index, (title, detail) in enumerate(
                    (
                        ("01 / Run a lab", "Open a week and choose Run offline or Run live. Output streams into the console."),
                        (
                            "02 / Study five days",
                            "Every week opens into five 8-hour study days with official sources, build tasks, and checkpoints.",
                        ),
                        ("03 / Check yourself", "Finish with a checkpoint quiz and read the explanations for misses."),
                    ),
                    start=1,
                ):
                    with ui.element("div").classes("status-tile"):
                        ui.label(f"Step {index}").classes("tile-label")
                        ui.label(title.split(" / ")[1]).classes("tile-value")
                        ui.label(detail).classes("tile-detail")


@ui.page("/research")
def research_page() -> None:
    with _shell("research"):
        with ui.element("section").classes("reveal-1"):
            with ui.element("div").classes("eyebrow"):
                ui.label("Research dossier")
            with ui.element("h1").classes("page-title"):
                ui.html("The <em>field notes.</em>", sanitize=False)
            with ui.element("p").classes("lede"):
                ui.label(
                    "Architecture, capability comparison, release highlights, migration mapping, decision guide, "
                    "and the official sources behind the four-week course."
                )
        with ui.element("div").classes("markdown-card reveal-2"):
            ui.markdown(course.load_research())


def _week_hero(info: course.WeekInfo, snapshot: dict[str, Any]) -> None:
    with ui.element("section").classes("week-hero reveal-1"):
        ui.label(f"{info.number:02d}").classes("week-hero-num")
        with ui.element("div").classes("week-hero-copy"):
            with ui.element("div").classes("eyebrow"):
                ui.label(info.kicker)
            with ui.element("h1").classes("week-title"):
                ui.label(info.theme)
            with ui.element("p").classes("week-desc"):
                ui.label(info.description)
            with ui.element("div").classes("chip-row"):
                _chip("OpenAI Agents SDK", "teal")
                _chip("Claude Agent SDK", "clay")
                _chip("5 days · 40 h", "gold")
                _chip("Live: " + snapshot["mode"], "teal" if snapshot["live"] else "")


def _render_lab(info: course.WeekInfo, snapshot: dict[str, Any]) -> None:
    state: dict[str, Any] = {"runner": None, "dialog": None, "after_rule": False}
    log: Any = None
    status: Any = None
    status_label: Any = None
    run_offline_btn: Any = None
    run_live_btn: Any = None
    stop_btn: Any = None

    def set_status(kind: str, text: str) -> None:
        status.classes(replace=f"run-status {kind}".strip())
        status_label.set_text(text)

    def push_line(line: str, cls: str | None = None) -> None:
        if cls is None:
            stripped = line.strip()
            if set(stripped) == {"="} and len(stripped) >= 8:
                state["after_rule"] = True
                log.push(" ", classes="log-line log-dim")
                return
            if state.pop("after_rule", False) and stripped:
                cls = "log-section"
            else:
                cls = _line_class(line)
        log.push(line if line.strip() else " ", classes=f"log-line {cls}")

    async def ask_approval(prompt: str) -> bool:
        runner: LabRunner | None = state["runner"]
        if runner is not None and runner.cancelled:
            return False
        set_status("running", "Waiting for approval")
        with ui.dialog().props("persistent") as dialog, ui.card().classes("approval-card"):
            ui.label("Operator approval").classes("dialog-eyebrow")
            ui.label("Pause before a side effect").classes("dialog-title")
            ui.label(prompt).classes("dialog-body")
            with ui.element("div").classes("dialog-actions"):
                ui.button("Deny", color=None, on_click=lambda: dialog.submit("deny")).classes("btn-danger").props(
                    "unelevated no-caps"
                )
                ui.button("Approve", color=None, on_click=lambda: dialog.submit("approve")).classes("btn-primary").props(
                    "unelevated no-caps"
                )
        state["dialog"] = dialog
        result = await dialog
        if state.get("dialog") is dialog:
            state["dialog"] = None
        try:
            dialog.delete()
        except Exception:
            pass
        approved = result == "approve"
        push_line(f"[operator] {'Approved' if approved else 'Denied'}", "log-approval")
        if not (state["runner"] is not None and state["runner"].cancelled):
            set_status("running", "Running")
        return approved

    async def run_mode(mode: Mode) -> None:
        runner: LabRunner | None = state["runner"]
        if runner is not None and runner.running:
            ui.notify("A lab run is already in progress.", type="warning")
            return
        log.clear()
        state["after_rule"] = False
        push_line(f"[system] Starting {info.theme} — {mode} run", "log-info")
        runner = LabRunner(info.number, mode, on_line=push_line, on_prompt=ask_approval)
        state["runner"] = runner
        run_offline_btn.disable()
        run_live_btn.disable()
        stop_btn.enable()
        set_status("running", f"{mode.title()} run")
        started = time.monotonic()
        code = -1
        try:
            code = await runner.run()
        except Exception as exc:
            push_line(f"[error] {type(exc).__name__}: {exc}", "log-error")
        finally:
            elapsed = time.monotonic() - started
            run_offline_btn.enable()
            if snapshot["live"]:
                run_live_btn.enable()
            stop_btn.disable()
            if runner.cancelled:
                set_status("", "Stopped")
                push_line(f"[system] Stopped after {elapsed:.1f}s", "log-warn")
            elif code == 0:
                set_status("done", f"{mode.title()} complete")
                push_line(f"[system] Finished in {elapsed:.1f}s", "log-ok")
            else:
                set_status("failed", f"{mode.title()} exited {code}")
                push_line(f"[system] Process exited with code {code}", "log-error")

    async def stop_run() -> None:
        dialog = state.get("dialog")
        if dialog is not None:
            try:
                dialog.delete()
            except Exception:
                pass
            state["dialog"] = None
        runner: LabRunner | None = state["runner"]
        if runner is not None and runner.running:
            await runner.cancel()
            push_line("[system] Stop requested by operator.", "log-warn")

    with ui.element("div").classes("reveal-2"):
        with ui.element("div").classes("run-bar"):
            run_offline_btn = ui.button(
                "Run offline", color=None, on_click=partial(run_mode, "offline")
            ).classes("btn-primary").props("unelevated no-caps")
            run_live_btn = ui.button(
                "Run live", color=None, on_click=partial(run_mode, "live")
            ).classes("btn-outline").props("unelevated no-caps")
            if not snapshot["live"]:
                run_live_btn.disable()
                run_live_btn.tooltip("Add OPENROUTER_API_KEY (or native keys) to .env to enable live runs.")
            stop_btn = ui.button("Stop", color=None, on_click=stop_run).classes("btn-ghost").props("unelevated no-caps")
            stop_btn.disable()
            ui.element("div").classes("run-bar-spacer")
            with ui.element("div").classes("run-status") as status:
                ui.element("div").classes("status-dot")
                status_label = ui.label("Ready")
        with ui.element("div").classes("console-card"):
            with ui.element("div").classes("console-head"):
                ui.element("div").classes("console-dot")
                ui.element("div").classes("console-dot")
                ui.element("div").classes("console-dot")
                ui.label("lab output · streamed").classes("console-title")
            log = ui.log(max_lines=900).classes("console-log")
            log.push("Choose Run offline or Run live. Output appears here as it is produced.", classes="log-line log-dim")
        with ui.element("p").classes("lab-note"):
            ui.html(
                "<strong>Approvals:</strong> live Week 3/4 demos pause for a browser dialog instead of a terminal prompt. "
                "Live runs use the configured route: " + snapshot["mode"] + ".",
                sanitize=False,
            )


def _render_day(day: StudyDay) -> None:
    with ui.element("article").classes("day-plan"):
        with ui.element("header").classes("day-head"):
            ui.label(f"Day {day.day:02d} / 05").classes("day-kicker")
            with ui.element("h3").classes("day-title"):
                ui.label(day.title)
            ui.label(day.focus).classes("day-focus")
            with ui.element("div").classes("chip-row"):
                _chip(f"{day.total_hours:g} hours", "teal")
                _chip(f"{day.total_minutes} minutes", "gold")
                _chip(f"{len(day.blocks)} study blocks", "")
        with ui.element("div").classes("day-outcomes"):
            ui.label("After this day you can").classes("day-section-label")
            for outcome in day.outcomes:
                with ui.element("div").classes("outcome-line"):
                    ui.markdown(outcome).classes("outcome-text lesson-inline-md")

        with ui.element("div").classes("schedule-head"):
            ui.label("The eight-hour route").classes("schedule-title")
            minutes = " + ".join(str(block.minutes) for block in day.blocks)
            ui.label(f"{minutes} = {day.total_minutes} min").classes("schedule-summary")

        with ui.element("div").classes("schedule"):
            for start, end, block in day.schedule():
                with ui.element("section").classes("study-block"):
                    with ui.element("div").classes("block-rail"):
                        ui.label(f"{format_clock(start)}–{format_clock(end)}").classes("block-time")
                        ui.label(f"{block.minutes} min").classes("block-duration")
                    with ui.element("div").classes("block-main"):
                        with ui.element("div").classes("block-top"):
                            with ui.element("span").classes(f"block-kind kind-{block.kind.lower()}"):
                                ui.label(block.kind)
                            with ui.element("h4").classes("block-title"):
                                ui.label(block.title)
                        with ui.element("div").classes("block-body"):
                            ui.markdown(block.body).classes("block-markdown")
                        if block.tasks:
                            with ui.element("div").classes("block-tasks"):
                                ui.label("Do this").classes("block-tasks-label")
                                for task in block.tasks:
                                    ui.markdown(task).classes("block-task block-task-md")

        with ui.element("div").classes("lab-anchor"):
            with ui.element("div").classes("lab-anchor-copy"):
                ui.label("Lab anchor").classes("tile-label")
                ui.label("Run it in the Lab block or repeat it at the end of the day.").classes("lab-anchor-note")
            with ui.element("code").classes("lab-command"):
                ui.label(day.lab)

        with ui.element("div").classes("lesson-two-col"):
            with ui.element("div").classes("lesson-card checkpoint-card"):
                ui.label("End-of-day checkpoint").classes("day-section-label")
                for index, question in enumerate(day.checkpoint, start=1):
                    with ui.element("div").classes("checkpoint-line"):
                        ui.label(f"{index:02d}").classes("checkpoint-num")
                        ui.markdown(question).classes("checkpoint-text lesson-inline-md")
            with ui.element("div").classes("lesson-card deliverable-card"):
                ui.label("Deliverable").classes("day-section-label")
                ui.markdown(day.deliverable).classes("deliverable-text lesson-inline-md")

        with ui.element("div").classes("sources-card"):
            ui.label("Official sources").classes("day-section-label")
            with ui.element("div").classes("source-list"):
                for source in day.sources:
                    with ui.link(target=source.url, new_tab=True).classes("source-link"):
                        ui.label(source.label)
                        ui.label("↗").classes("source-arrow")


def _render_lesson(info: course.WeekInfo) -> None:
    plan = course.load_lesson_plan(info.number)
    with ui.element("div").classes("lesson-plan reveal-2"):
        with ui.element("section").classes("lesson-summary"):
            with ui.element("div").classes("lesson-summary-copy"):
                with ui.element("div").classes("eyebrow"):
                    ui.label("Lesson plan · five days")
                with ui.element("h2").classes("lesson-heading"):
                    ui.label("Five days, forty hours.")
                ui.label(plan.summary).classes("lesson-summary-text")
            with ui.element("div").classes("lesson-summary-side"):
                with ui.element("div").classes("chip-row"):
                    _chip("5 study days", "teal")
                    _chip("8 h per day", "gold")
                    _chip("40 h total", "clay")
                with ui.element("div").classes("lesson-project"):
                    ui.label("Weekly project").classes("tile-label")
                    ui.markdown(plan.weekly_project).classes("lesson-project-text lesson-inline-md")

        with ui.tabs().classes("day-tabs") as day_tabs:
            for day in plan.days:
                ui.tab(f"day-{day.day}", f"Day {day.day:02d}")
        with ui.tab_panels(day_tabs, value="day-1").classes("day-panels"):
            for day in plan.days:
                with ui.tab_panel(f"day-{day.day}"):
                    _render_day(day)

        with ui.expansion("Week overview & lab reference").classes("lesson-readme"):
            with ui.element("div").classes("markdown-card lesson-readme-card"):
                ui.markdown(course.load_readme(info.number))


def _render_quiz(week: int) -> None:
    quiz = course.load_quiz(week)
    cards: list[tuple[dict[str, Any], Any]] = []
    radios: list[Any] = []
    with ui.element("div").classes("quiz-wrap reveal-2"):
        for index, item in enumerate(quiz, start=1):
            with ui.element("div").classes("quiz-card"):
                with ui.element("div").classes("quiz-qtop"):
                    ui.label(f"Question {index:02d} / {len(quiz):02d}").classes("quiz-qnum")
                with ui.element("div").classes("quiz-question"):
                    ui.label(item["question"])
                options = {letter: f"{letter}. {text}" for letter, text in item["options"].items()}
                radio = ui.radio(options, value=None).classes("quiz-radio")
                feedback = ui.label("").classes("quiz-feedback")
                feedback.set_visibility(False)
                cards.append((item, feedback))
                radios.append(radio)
        result_area = ui.element("div").classes("quiz-result")
        with result_area:
            score_label = ui.label("0/0").classes("quiz-result-score")
            with ui.element("div").classes("quiz-result-copy"):
                ui.label("Quiz checked").classes("quiz-result-title")
                result_detail = ui.label("").classes("quiz-result-detail")
            ui.button("Retake", color=None, on_click=lambda: ui.navigate.reload()).classes("btn-outline").props(
                "unelevated no-caps"
            )
        result_area.set_visibility(False)

        def check_answers() -> None:
            score = 0
            for radio, (item, feedback) in zip(radios, cards):
                chosen = radio.value
                correct = chosen == item["answer"]
                if correct:
                    score += 1
                feedback.set_text(
                    ("Correct. " if correct else f"Not quite — correct answer: {item['answer']}. ")
                    + str(item["explanation"])
                )
                feedback.classes(replace="quiz-feedback " + ("correct" if correct else "wrong"))
                feedback.set_visibility(True)
            score_label.set_text(f"{score}/{len(quiz)}")
            result_detail.set_text(
                "Strong work — you can explain the difference."
                if score == len(quiz)
                else "Read the explanations and retake when ready; every miss is a field note."
            )
            result_area.set_visibility(True)
            check_btn.disable()

        check_btn = ui.button("Check answers", color=None, on_click=check_answers).classes("btn-primary").props(
            "unelevated no-caps"
        )


@ui.page("/week/{week}")
def week_page(week: str) -> None:
    try:
        number = int(week)
    except ValueError:
        number = -1
    info = course.get_week(number)
    if info is None:
        with _shell(""):
            _not_found()
        return
    snapshot = course.provider_snapshot()
    with _shell(f"week{number}"):
        _week_hero(info, snapshot)
        with ui.tabs().classes("week-tabs") as tabs:
            ui.tab("lab", "Lab")
            ui.tab("lesson", "Lesson")
            ui.tab("quiz", "Quiz")
        with ui.tab_panels(tabs, value="lab").classes("w-full"):
            with ui.tab_panel("lab"):
                _render_lab(info, snapshot)
            with ui.tab_panel("lesson"):
                _render_lesson(info)
            with ui.tab_panel("quiz"):
                _render_quiz(number)


def main() -> None:
    host = os.getenv("WEBUI_HOST", "127.0.0.1")
    port = int(os.getenv("WEBUI_PORT", "8080"))
    show = os.getenv("WEBUI_OPEN", "").strip().lower() in {"1", "true", "yes"}
    ui.run(
        host=host,
        port=port,
        title=APP_NAME,
        favicon="✦",
        dark=True,
        reload=False,
        show=show,
        show_welcome_message=True,
    )


if __name__ in {"__main__", "__mp_main__"}:
    main()
