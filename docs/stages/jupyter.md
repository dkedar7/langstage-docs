---
title: Chat with a LangGraph agent in JupyterLab
description: A JupyterLab chat sidebar that gives your own LangGraph agent access to your notebooks and files.
---

# JupyterLab — `langstage-jupyter`

The JupyterLab stage: a chat sidebar that gives your LangGraph agent access to
notebooks and files, for natural-language data-science work without leaving the
lab.

[:material-github: dkedar7/langstage-jupyter](https://github.com/dkedar7/langstage-jupyter){ .md-button }
[:material-package: PyPI](https://pypi.org/project/langstage-jupyter/){ .md-button }

## Quickstart

Instead of `jupyter lab`, use the launcher. It picks a free port, generates an auth
token, sets the environment the sidebar needs, and starts JupyterLab:

<!-- snippet: run server needs=my_agent.py -->
```bash
pip install langstage-jupyter

langstage-jupyter --demo                      # keyless echo agent
langstage-jupyter -a my_agent.py:graph        # your agent
langstage-jupyter                             # the default agent (needs ANTHROPIC_API_KEY)
```

<figure markdown="span">
  ![Chat sidebar in JupyterLab](../assets/screenshots/jupyter-light.png){ width="360" }
  ![Chat sidebar, dark](../assets/screenshots/jupyter-dark.png){ width="360" }
  <figcaption>The chat sidebar, light and dark. It follows JupyterLab's own theme.</figcaption>
</figure>

!!! tip "If something goes wrong"
    [Troubleshooting](../getting-started/troubleshooting.md) covers [a missing API key](../getting-started/troubleshooting.md#no-api-key-it-may-say-connection-error), ["Event loop is closed"](../getting-started/troubleshooting.md#the-second-turn-fails-with-event-loop-is-closed), [a busy port](../getting-started/troubleshooting.md#the-port-is-already-in-use), and more.

## Demo

<figure markdown="span">
  ![Animated demo: a notebook cell runs, then the LangStage sidebar streams a demo_lookup tool call and pauses for approval, and Approve resumes the turn](../assets/demos/jupyter.gif){ width="760" loading="lazy" }
  <figcaption>The keyless tool demo agent in the sidebar, next to an open notebook: a tool call, then an approval card that resumes the turn.</figcaption>
</figure>

## Launcher options

| Option | What it does |
|---|---|
| `-a`, `--agent SPEC` | The agent to load. |
| `--demo` | The built-in keyless echo agent. |
| `--show-config [--json]` | Print the resolved config and exit. |
| `--verify` | Load the agent and run one real turn; exit `0`/`1`. |
| `--ask "PROMPT"` | Run one turn, print the reply, exit (`0` complete, `1` error, `2` interrupted). No browser, no server. |
| `--serve-check` | Boot the server extension headless and serve one turn over HTTP; exit `0`/`1`. |
| `--check-connection` | For manual setups: check that `LANGSTAGE_JUPYTER_SERVER_URL` and `LANGSTAGE_JUPYTER_TOKEN` reach a running Jupyter; exit `0`/`1`. |
| `--version` | Print the version. |

Every other option is passed through to `jupyter lab` (`--no-browser`, `--port 8889`,
`--ServerApp.root_dir=…`).

With `--no-browser` and the token the launcher generates, a launch in a terminal prints
the login URL once (`Open: http://localhost:8888/lab?token=…`). When the output goes to
a log or CI, it prints a pointer instead: run `jupyter server list` for the URL. To fix
the token yourself, set `LANGSTAGE_JUPYTER_TOKEN` (since 0.6.62).

- `--ask` takes its prompt as the next argument. For a prompt that starts with `-`,
  write `--ask=VALUE`. A bare `--ask` or `-a` is an error, not a launch.
- `-a=SPEC` works like `--agent=SPEC`.
- A malformed spec (for example `-a my_agent.py` with no `:graph`) is an error. It
  never silently falls back to the default agent.

<!-- snippet: check -->
```bash
langstage-jupyter --demo --ask "hello"                          # keyless one-shot
langstage-jupyter -a my_agent.py:graph --ask "2+2?" | grep -q 4 # with a real model: stdout is only the reply
langstage-jupyter -a my_agent.py:graph --serve-check            # the HTTP endpoint works
```

## Ports and several sessions

Each launch is its own process with its own port and token, and its notebook tools
talk only to its own Jupyter server:

<!-- snippet: check -->
```bash
langstage-jupyter -a agent_a.py:graph    # -> localhost:8888
langstage-jupyter -a agent_b.py:graph    # -> localhost:8889
```

Without `--port`, the launcher scans `8888`–`8987` (`LANGSTAGE_JUPYTER_PORT_ATTEMPTS`
widens it) and takes the first port that is free on every local address (the
wildcard address, `127.0.0.1` and `::1`), so a second plain launch moves to the next
free port on Windows too. The printed URL and the agent's notebook tools use that
port. A pinned port (`--port` or `--ServerApp.port`) that is busy fails the launch
instead of moving, because the agent's notebook tools point at the port you pinned.
`--port 0` is refused for the same reason.

Two sessions launched from the same
directory serve the same notebooks, so launch from different directories for
separate workspaces.

## The workspace root

The agent's file tools and its notebook tools must agree on one directory:

- Without a pinned workspace, it's the directory JupyterLab serves (where you
  launched). `LANGSTAGE_WORKSPACE_ROOT` is set to it **before** your agent is
  imported, so an agent can read it at import time.
- With a pinned `LANGSTAGE_WORKSPACE_ROOT` (env, `[workspace] root` in
  `langstage.toml`, or the launch directory's `.env`), the launcher serves that
  directory (`--ServerApp.root_dir`), so the file browser, the file tools and the
  notebook tools all use it.
- With no Jupyter server at all, as in `--ask` and `--verify`, the notebook tools
  read and write files on disk under the same root: the pinned workspace, or else
  the directory you ran from (since 0.6.59).
- If you pass your own `--notebook-dir` / `--ServerApp.root_dir`, or start
  `jupyter lab` yourself, and it differs from the pinned workspace, the launcher and
  the server log warn you, naming both directories.
- Notebook tools refuse paths that leave the serving root (`..`, a drive letter, a
  UNC path).

## Notebook tools and open tabs

The default agent can create, edit and run notebooks. When the agent writes to a
notebook that is open in a tab (`create_notebook`, `insert_*_cell`, `modify_cell`,
`delete_cell`, `execute_cell`), the tab **reloads** from disk, so your next save
doesn't overwrite the agent's cells, and the cell you were on stays active (0.6.66). If the tab has unsaved edits of yours, it isn't
reloaded (that would discard them); the sidebar says so and points you to
**File > Reload Notebook from Disk**.

To keep typing while the agent works and keep both sides, install
[`jupyter-collaboration`](https://github.com/jupyterlab/jupyter-collaboration)
(`pip install jupyter-collaboration`) and restart JupyterLab: the agent's edits then
merge into the open notebook. It also makes JupyterLab save continuously and adds its
own sharing controls, so it's optional.

A model often sends several notebook calls in one message. Calls on the same notebook run
one at a time, in the order the model listed them, so "insert, then run the last cell" runs
the new cell (0.6.68). Upgrade if you are on an older version: those calls overlapped, which
lost cells and could leave the notebook file unreadable.

`execute_cell` uses the notebook's running kernel. If it has none, it starts the one the
notebook names, such as your project's environment, or `python3` when it names none
(0.6.68). If that kernel isn't installed, the agent is told so and nothing runs.

`execute_cell` interrupts the kernel when a cell times out and keeps its partial
output, and a cell that reads stdin (`input()`) fails at once instead of hanging. If the
kernel dies mid-cell (often out of memory), it says so within seconds, and that every
variable is lost, instead of waiting out the timeout (0.6.66).

The agent can also read what a cell already produced. Asked "why did this cell fail?"
with the cursor in that cell, or "why did cell 4 fail?", it calls `read_cell_outputs`, which returns the cell's saved output and traceback without
running the cell again, so the cell's side effects aren't repeated.
`get_notebook_state` lists the cells whose saved outputs hold an error. Both read the
notebook as last saved, and the sidebar saves your open notebooks before each turn,
so a run you just did is visible to them, in any tab. Long output keeps its start and
its end, and an image is shown as a placeholder such as `<image/png>`.

### Your own agent

A custom agent gets the notebook tools only if you pass them. Leave them out and it
can still read and write files, but not create, edit or run cells.

!!! warning "Needs deepagents and an API key"
    This recipe uses `deepagents` and Anthropic:
    `pip install deepagents langchain-anthropic` and set `ANTHROPIC_API_KEY`.

<!-- snippet: check -->
```python title="my_agent.py"
import os

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langgraph.checkpoint.memory import MemorySaver
from langstage_jupyter.notebook_tools import NOTEBOOK_TOOLS

# Set by langstage-jupyter before your agent is imported.
workspace = os.getenv("LANGSTAGE_WORKSPACE_ROOT", ".")

agent = create_deep_agent(
    name="my-custom-agent",                     # shown in the chat header
    model="anthropic:claude-sonnet-4-6",
    backend=FilesystemBackend(root_dir=workspace, virtual_mode=True),
    checkpointer=MemorySaver(),
    tools=[*NOTEBOOK_TOOLS],                    # add your own tools too
)
```

<!-- snippet: check -->
```bash
langstage-jupyter -a my_agent.py:agent
```

For a complete agent built this way, see the Gallery's
[notebook fix](../gallery/notebook-fix.md): it traces a failing cell to how the data
was loaded, fixes that cell once you approve, and reruns the notebook.

### Ask before running a cell

Agents run cells without asking unless you turn approval on. For the default agent, set
`LANGSTAGE_ASK_BEFORE_RUN=true`, or put this in `langstage.toml` (since 0.6.74):

<!-- snippet: skip -->
```toml
[jupyter]
ask_before_run = true
```

It then waits before it runs or deletes a cell. In your own agent, name the tools that should
wait:

<!-- snippet: skip -->
```python
agent = create_deep_agent(
    ...,
    tools=[*NOTEBOOK_TOOLS],
    interrupt_on={"execute_cell": True, "delete_cell": True},
)
```

The approval card shows the code of the cell it would run or delete (since 0.6.72). If the
cell changes before you press **Approve**, nothing runs: the sidebar shows the new code and
asks again. The code on the card is the only code that can run (since 0.6.73). If the agent
edits a cell and runs it in one message, that run is refused and it has to ask again.

## In the sidebar

Open a tool call in the sidebar to see its arguments and what it returned: a cell's
output, or the traceback the agent saw. A call that failed says **failed** without opening
it (since 0.6.71).

- **Context-aware.** Each message carries the focused notebook or file, the current
  directory, your selection, and the cell your cursor is in, with its type and
  whether its last run raised an error (since 0.6.61). So you can leave the cursor
  in a failed cell and ask "why did this cell fail?" without counting cells.
- **Saves before a turn.** Before sending your message or approval, the sidebar
  saves every open notebook with unsaved changes, so the agent reads what you see in
  any tab. The saves run together and wait at most 5 seconds; one that fails or is slow
  is noted, and the turn goes out anyway. Other file types, read-only notebooks and
  clean ones are left alone. To turn it off, set `save_before_turn = false` under
  `[jupyter]` in `langstage.toml`, or `LANGSTAGE_SAVE_BEFORE_TURN=false`.
- **Reasoning** from reasoning models shows in a collapsed **Thinking** block above
  the answer.
- **Markdown replies** with tables, task lists, strikethrough and math (since 0.6.69).
  `\( … \)`, `\[ … \]` and `$$ … $$` are typeset with JupyterLab's own MathJax; a single
  `$` is left alone, so "$5 and $10" stays money. A web link opens a new browser tab.
- **Progress** your agent reports shows under the typing dots while it works. See
  [Show progress from a long tool](../guides/recipes.md#show-progress-from-a-long-tool).
- **Human-in-the-loop.** A paused agent shows **Approve**, **Reject** and **Edit**
  buttons for the verbs the interrupt allows. Agents don't pause on their own: see
  [Ask before running a cell](#ask-before-running-a-cell) and
  [Human-in-the-loop](../guides/human-in-the-loop.md).
- **⟳ Reload** reloads your agent without restarting JupyterLab. **Clear** starts
  a new thread.
- **Status light.** Green: the agent can run a turn. Orange: it loaded but can't run
  yet (for example `ANTHROPIC_API_KEY` is missing for the default agent); hover for
  what to fix. Red: the agent module didn't load.
- **Works under a base URL.** Behind JupyterHub (`/user/<name>/`) or with
  `--ServerApp.base_url`, the sidebar's requests follow the server's base URL.

## Configuration

The same spec and config as every stage: `-a`, `LANGSTAGE_AGENT_SPEC`, or
`[agent] spec` in `langstage.toml`. Jupyter-specific settings:

| Env var | Purpose | Default |
|---|---|---|
| `LANGSTAGE_JUPYTER_TOKEN` (`jupyter.token`) | Pin the launcher's token. | generated |
| `LANGSTAGE_JUPYTER_SERVER_URL` | Server URL, for manual setups only. | set by the launcher |
| `LANGSTAGE_JUPYTER_PORT_ATTEMPTS` | How many ports to scan. | `100` |
| `LANGSTAGE_ASK_BEFORE_RUN` (`jupyter.ask_before_run`) | The default agent [asks before it runs or deletes a cell](#ask-before-running-a-cell). A value that isn't true or false counts as true. | `false` |
| `LANGSTAGE_MODEL_TEMPERATURE` | The default agent's temperature. An unusable value is ignored with a note. | `0.0` |

The launcher picks the token in this order: `--IdentityProvider.token` /
`--ServerApp.token`, then `LANGSTAGE_JUPYTER_TOKEN`, then `JUPYTER_TOKEN`, then a
generated one. The banner masks it.

**Manual setup.** To run plain `jupyter lab`, set `LANGSTAGE_JUPYTER_SERVER_URL`
and `LANGSTAGE_JUPYTER_TOKEN` yourself, start
`jupyter lab --IdentityProvider.token=$LANGSTAGE_JUPYTER_TOKEN` on the matching
port, and confirm with `langstage-jupyter --check-connection`.
