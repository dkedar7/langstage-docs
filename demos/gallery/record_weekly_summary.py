"""Record the weekly-summary gallery clip: Hermes remembering across two sessions.

Session one: the shop owner explains how they want the Monday sales summary and asks
Hermes to remember it, then asks for week 47. Session two, a fresh ``chat`` with a new
session id: "Monday summary, please." and nothing else. Then ``memory show --history``
shows what the agent saved, when, and in which session.

Drives ``langstage-hermes chat`` in a pseudo-terminal with pexpect (Linux or macOS,
or WSL on Windows) and writes an asciinema cast; ``render_cast.py`` makes the video.
The home directory is a throwaway ``/home/northwind`` (``HOME`` points there), so the
paths on screen are the example's own, and nothing lands in your real Hermes home.

    OPENROUTER_API_KEY=... python demos/gallery/record_weekly_summary.py weekly-summary.cast
    python demos/gallery/render_cast.py weekly-summary.cast weekly-summary "shop — langstage-hermes"

Without OPENROUTER_API_KEY it uses ANTHROPIC_API_KEY and the example's own config.
"""
from __future__ import annotations

import os
import shutil
import sys
import time
from pathlib import Path

import pexpect

from record_terminal import COLS, ROWS, Cast, type_slowly

REPO = Path(__file__).resolve().parents[2]
EXAMPLE = REPO / "gallery" / "weekly-summary"
HOME = Path(os.environ.get("GALLERY_HOME", "/home/northwind"))
PROMPT = r"\r\n> "  # the chat REPL's input prompt
FIRST = ("I'm Sam, I run Northwind Outfitters. Every Monday I'll ask for a sales summary "
         "from sales/: total revenue, then the top 3 products, then any product with returns "
         "over 5% of units. Whole dollars, no tables. Remember that, and do W47 now.")
SECOND = "Monday summary, please."
AFTER = "langstage-hermes memory show --history"


def main() -> None:
    out = Path(sys.argv[1])
    shutil.rmtree(HOME, ignore_errors=True)
    shop = HOME / "shop"
    shutil.copytree(EXAMPLE / "workspace", shop)
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("LANGSTAGE_HERMES_", "HERMES_", "DEEPAGENT_"))}
    env.update({"HOME": str(HOME), "TERM": "xterm-256color", "COLUMNS": str(COLS), "LINES": str(ROWS),
                "PYTHONIOENCODING": "utf-8", "LANGSTAGE_SUPPRESS_LEGACY_NOTICE": "1",
                "PS1": "\\[\\e[38;5;111m\\]shop\\[\\e[0m\\] $ "})
    if env.get("OPENROUTER_API_KEY"):
        # The same model through OpenRouter's OpenAI-compatible API.
        model = "openai:anthropic/claude-sonnet-5"
        env.update({"OPENAI_API_KEY": env["OPENROUTER_API_KEY"],
                    "OPENAI_BASE_URL": env.get("GALLERY_BASE_URL", "https://openrouter.ai/api/v1"),
                    "LANGSTAGE_HERMES_MODEL_DEFAULT": model, "LANGSTAGE_HERMES_MODEL_AUX": model})
    cast = Cast()
    child = pexpect.spawn("bash", ["--norc", "--noprofile"], cwd=str(shop), env=env, encoding="utf-8",
                          dimensions=(ROWS, COLS), timeout=600)
    child.logfile_read = cast
    try:
        run(child)
    except Exception:
        cast.save(out.with_suffix(".partial.cast"), "langstage-hermes: weekly-summary (failed)")
        print("FAILED; last output:", repr((child.before or "")[-1500:]))
        raise
    cast.save(out, "langstage-hermes: weekly-summary")
    print(f"wrote {out} ({len(cast.events)} events, {cast.events[-1][0]:.0f}s)")


def say(child: pexpect.spawn, text: str, read: float) -> None:
    """Type a message, wait for the turn to end, then leave its answer up for ``read`` s."""
    type_slowly(child, text)
    time.sleep(0.6)
    child.send("\r")
    child.expect(PROMPT, timeout=600)
    time.sleep(read)


def session(child: pexpect.spawn, text: str, read: float) -> None:
    type_slowly(child, "langstage-hermes chat")
    time.sleep(0.4)
    child.send("\r")
    child.expect("session", timeout=120)  # the banner's context block
    child.expect(PROMPT, timeout=60)
    time.sleep(1.2)
    say(child, text, read)
    type_slowly(child, "/quit")
    child.send("\r")
    child.expect(r"\$ ", timeout=60)
    time.sleep(1.0)


def run(child: pexpect.spawn) -> None:
    child.expect(r"\$ ")
    time.sleep(0.8)
    session(child, FIRST, read=5.0)
    child.send("clear\r")  # the second session starts on a clean screen
    child.expect(r"\$ ")
    time.sleep(0.6)
    session(child, SECOND, read=6.0)
    type_slowly(child, AFTER)
    child.send("\r")
    child.expect(r"\$ ", timeout=60)
    time.sleep(5.0)
    child.logfile_read = None  # end on the history, not on `exit`
    child.sendline("exit")
    child.expect(pexpect.EOF, timeout=30)


if __name__ == "__main__":
    main()
