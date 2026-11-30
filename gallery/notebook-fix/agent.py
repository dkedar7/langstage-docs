"""Notebook co-pilot: finds why a cell failed, fixes the cause, and reruns the notebook.

The notebook tools come from langstage-jupyter. The agent reads a failed cell's saved
traceback with ``read_cell_outputs`` (without running it again), looks at the data,
and proposes a fix. Changing a cell waits for your approval in the sidebar; after
you approve, the agent reruns the cells and reports what changed.

Run it in JupyterLab (from this folder):

    pip install langstage-jupyter pandas langchain-anthropic
    export ANTHROPIC_API_KEY=...        # or OPENROUTER_API_KEY=... (pip install langchain-openai)
    cd workspace && langstage-jupyter -a ../agent.py:graph

Open returns.ipynb, run all cells, and ask: "The return-rate cell fails. Can you find
out why and fix it?"
"""

from __future__ import annotations

import os

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langstage_core import Workspace, workspace_root
from langstage_jupyter.notebook_tools import NOTEBOOK_TOOLS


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


@tool
def peek_file(path: str, lines: int = 6) -> str:
    """The first ``lines`` lines of a text file in the workspace, exactly as written
    (quotes, separators and all). Use it to see how a data file is formatted."""
    target = Workspace(workspace_root()).subpath(path)
    with target.open(encoding="utf-8") as f:
        return "".join(line for _, line in zip(range(lines), f))


INSTRUCTIONS = """\
You help analysts with their Jupyter notebooks.

- Read before you change anything: read_cell_outputs for a failed cell's traceback,
  read_cell for its source, peek_file for the data it loads.
- Fix the cause, not the symptom. If the error comes from how the data was loaded,
  fix the cell that loads it rather than patching the cell that failed.
- Change as little as possible, and keep the analyst's style.
- After a fix, run the changed cell and every cell after it, in order, and check
  the outputs.
- Finish in two or three sentences: what was wrong, what you changed, and one thing
  the fixed output shows.
"""

graph = create_agent(
    make_model(),
    tools=[*NOTEBOOK_TOOLS, peek_file],
    system_prompt=INSTRUCTIONS,
    middleware=[HumanInTheLoopMiddleware(interrupt_on={
        "modify_cell": {"allowed_decisions": ["approve", "reject"],
                        "description": "Wren wants to change a cell. Check the new code below."},
        "delete_cell": {"allowed_decisions": ["approve", "reject"],
                        "description": "Wren wants to delete a cell."},
    })],
    name="Wren",
)
