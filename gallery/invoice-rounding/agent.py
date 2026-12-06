"""Repository fixer: runs the tests, finds why one fails, and fixes the code after you approve.

The agent works in the folder VS Code has open. It reads files and runs the test suite
freely; an edit waits for Approve or Reject in the LangStage panel. After you approve,
it runs the tests again and says what changed.

Run it in VS Code (from this folder):

    pip install langstage-vscode pytest langchain-anthropic
    export ANTHROPIC_API_KEY=...        # or OPENROUTER_API_KEY=... (pip install langchain-openai)
    code workspace                      # then set langstage.agentSpec to ../agent.py:graph

Ask in the panel: "One of the invoice tests fails. Can you find out why and fix it?"
"""

from __future__ import annotations

import os
import subprocess
import sys

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langstage_core import Workspace, workspace_root

SKIP = {".git", ".venv", "__pycache__", ".pytest_cache", ".langstage"}


def make_model():
    """Claude Sonnet 5: through OpenRouter when OPENROUTER_API_KEY is set, else directly."""
    if os.environ.get("OPENROUTER_API_KEY"):
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model="anthropic/claude-sonnet-5",
            base_url="https://openrouter.ai/api/v1",
            api_key=os.environ["OPENROUTER_API_KEY"],
        )
    return init_chat_model("anthropic:claude-sonnet-5")


def _ws() -> Workspace:
    return Workspace(workspace_root())


@tool
def list_files() -> str:
    """Every file in the repository, one relative path per line."""
    root = workspace_root()
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP)
        for name in sorted(filenames):
            found.append(os.path.relpath(os.path.join(dirpath, name), root).replace("\\", "/"))
    return "\n".join(found)


@tool
def read_file(path: str) -> str:
    """The text of a file in the repository, by its relative path."""
    return _ws().subpath(path).read_text(encoding="utf-8")


@tool
def edit_file(path: str, old: str, new: str) -> str:
    """Replace the exact text ``old`` with ``new`` in a file. ``old`` must appear once:
    pass only the lines you change (an import line, a return line), not the whole file."""
    target = _ws().subpath(path)
    text = target.read_text(encoding="utf-8")
    if text.count(old) != 1:
        return f"Not changed: the old text appears {text.count(old)} times in {path}."
    target.write_text(text.replace(old, new), encoding="utf-8")
    return f"Changed {path}."


@tool
def run_tests() -> str:
    """Run the test suite with pytest and return its output."""
    done = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider"],
        cwd=workspace_root(),
        capture_output=True,
        text=True,
        timeout=120,
    )
    return (done.stdout + done.stderr)[-4000:]


INSTRUCTIONS = """\
You help developers fix failing tests in their repository.

- Run the tests first, then read the failing test and the code it calls.
- Fix the code, not the test, unless the test itself is wrong. Say which you think it is.
- Change as little as possible and keep the file's style. Make one edit_file call
  per place you change, with only the lines that change as the old text (one to
  three lines), so the change is easy to review.
- After a change, run the tests again.
- Finish in two or three sentences: what was wrong, what you changed, and the test
  result.
"""

graph = create_agent(
    make_model(),
    tools=[list_files, read_file, edit_file, run_tests],
    system_prompt=INSTRUCTIONS,
    middleware=[HumanInTheLoopMiddleware(interrupt_on={
        "edit_file": {"allowed_decisions": ["approve", "reject"],
                      "description": "Moss wants to change a file. Check the old and new text below."},
    })],
    name="Moss",
)
