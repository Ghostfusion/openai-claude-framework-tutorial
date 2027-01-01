"""Stream existing lab CLI processes into the web UI.

The weekly lab modules already define the canonical offline/live demonstrations.
The browser runner launches them with unbuffered output and translates the
terminal ``ui.confirm`` prompts (``[y/N]`` / ``[Y/n]``) into awaitable web
callbacks so approvals can happen in a NiceGUI dialog.
"""

from __future__ import annotations

import asyncio
import os
import re
import sys
from collections.abc import Awaitable, Callable
from typing import Literal

from tutorial_kit.env import PROJECT_ROOT
from webui.course import WEEK_MODULES

Mode = Literal["offline", "live"]

PROMPT_TAIL_RE = re.compile(r"\[(?:y/N|Y/n)\]\s*$")
PROMPT_SUFFIX_RE = re.compile(r"\s*\[(?:y/N|Y/n)\]\s*$")


def clean_prompt(text: str) -> str:
    """Strip the terminal suffix from an approval prompt for dialog display."""
    return PROMPT_SUFFIX_RE.sub("", text).strip()


class OutputSplitter:
    """Turn raw process stdout chunks into lines and approval prompts.

    Prompts are written by ``input()`` without a trailing newline, so they must
    be detected at the tail of the buffer rather than waiting for ``\\n``.
    """

    def __init__(self) -> None:
        self.buffer = ""

    def feed(self, text: str) -> list[tuple[str, str]]:
        if not text:
            return []
        self.buffer += text.replace("\r\n", "\n").replace("\r", "\n")
        events: list[tuple[str, str]] = []
        while "\n" in self.buffer:
            line, self.buffer = self.buffer.split("\n", 1)
            events.append(("line", line))
        if PROMPT_TAIL_RE.search(self.buffer):
            prompt = self.buffer.strip()
            self.buffer = ""
            if prompt:
                events.append(("prompt", prompt))
        return events

    def flush(self) -> list[tuple[str, str]]:
        if not self.buffer:
            return []
        text, self.buffer = self.buffer, ""
        if PROMPT_TAIL_RE.search(text):
            return [("line", text.strip())]
        return [("line", line) for line in text.split("\n")]


class LabRunner:
    """Run one weekly lab CLI mode and stream its output to callbacks."""

    def __init__(
        self,
        week: int,
        mode: Mode,
        *,
        on_line: Callable[[str], None],
        on_prompt: Callable[[str], Awaitable[bool]],
    ) -> None:
        self.week = week
        self.mode = mode
        self.on_line = on_line
        self.on_prompt = on_prompt
        self._process: asyncio.subprocess.Process | None = None
        self._cancelled = False

    @property
    def running(self) -> bool:
        return self._process is not None and self._process.returncode is None

    @property
    def cancelled(self) -> bool:
        return self._cancelled

    async def cancel(self) -> None:
        """Terminate the child process, if it is still running."""
        self._cancelled = True
        process = self._process
        if process is None or process.returncode is not None:
            return
        try:
            process.terminate()
        except ProcessLookupError:
            return
        try:
            await asyncio.wait_for(process.wait(), timeout=5)
        except TimeoutError:
            try:
                process.kill()
            except ProcessLookupError:
                pass
            await process.wait()

    async def run(self) -> int:
        module = WEEK_MODULES[self.week]
        child_env = dict(os.environ)
        child_env["PYTHONUNBUFFERED"] = "1"
        args = [sys.executable, "-u", "-m", module, f"--{self.mode}"]
        process = await asyncio.create_subprocess_exec(
            *args,
            cwd=str(PROJECT_ROOT),
            env=child_env,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
        self._process = process
        splitter = OutputSplitter()

        async def handle(kind: str, text: str) -> None:
            if kind == "line":
                self.on_line(text)
                return
            prompt = clean_prompt(text)
            if prompt:
                self.on_line(f"[approval] {prompt}")
            approved = await self.on_prompt(prompt)
            if self._cancelled or process.returncode is not None or process.stdin is None:
                return
            try:
                process.stdin.write(b"y\n" if approved else b"n\n")
                await process.stdin.drain()
            except (BrokenPipeError, ConnectionResetError):
                pass

        try:
            assert process.stdout is not None
            while True:
                chunk = await process.stdout.read(1024)
                if not chunk:
                    break
                for kind, text in splitter.feed(chunk.decode("utf-8", errors="replace")):
                    await handle(kind, text)
            for kind, text in splitter.flush():
                await handle(kind, text)
            return await process.wait()
        except asyncio.CancelledError:
            await self.cancel()
            raise
        except Exception:
            await self.cancel()
            raise
