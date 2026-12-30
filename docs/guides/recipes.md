---
title: Recipes for LangGraph agents
description: "Short answers you can copy: OpenRouter models, MCP tools, approval before a tool runs, scheduled prompts, a reverse proxy, LangSmith tracing."
---

# Recipes

Short answers to common tasks, each one you can copy. Each recipe links to the page
with the details.

## Use any model through OpenRouter

LangStage runs whatever model your graph calls, so this is a change to your agent,
not to LangStage. OpenRouter speaks the OpenAI API, so point `ChatOpenAI` at it
(`pip install langchain-openai`):

<!-- snippet: check -->
```python
import os
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

model = ChatOpenAI(
    model="anthropic/claude-sonnet-5",            # any OpenRouter model id
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)
graph = create_agent(model, tools=[])
```

Then run it on any stage: `langstage-cli -a agent.py "hello"`,
`langstage run --agent agent.py:graph`, and so on. The same pattern works for any
OpenAI-compatible endpoint (a local vLLM or Ollama server, a gateway): change
`base_url`. A missing key can show up as a connection error, see
[Troubleshooting](../getting-started/troubleshooting.md#no-api-key-it-may-say-connection-error).

## Give the agent standing instructions

The system prompt belongs to your agent, so set it where you build the graph:

<!-- snippet: check -->
```python
from langchain.agents import create_agent

graph = create_agent(
    "anthropic:claude-sonnet-5",
    tools=[],
    system_prompt="You are Acme's support agent. Answer in three sentences or fewer.",
)
```

Every stage uses it as you wrote it. Hermes and Documents add instructions of their
own after yours, never in place of yours: Hermes adds your memory, user profile and
skills index ([details](../stages/hermes.md#add-hermes-to-an-existing-agent)), and
Documents adds its co-author prompt and a brief of the open document. For
instructions that only make sense in Documents, pass them as
`CodraftMiddleware(extra_prompt=...)`, which goes after the co-author prompt. The
[board update](../gallery/board-update.md) example does this.

## Ask before a tool runs

Add LangChain's `HumanInTheLoopMiddleware` and name the tools that need a yes:

<!-- snippet: check -->
```python
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware

def send_email(to: str, body: str) -> str:
    """Send an email."""
    return f"sent to {to}"

graph = create_agent(
    "anthropic:claude-sonnet-5",
    tools=[send_email],
    middleware=[HumanInTheLoopMiddleware(interrupt_on={"send_email": True})],
)
```

Every stage shows the pause and collects the decision: an approval card in the web
app, JupyterLab and VS Code, and a menu in the terminal. You don't need a
checkpointer for this. The stages attach one. To limit the choices, pass
`{"send_email": {"allowed_decisions": ["approve", "reject"]}}` instead of `True`.
[Human-in-the-loop](human-in-the-loop.md) covers the decision verbs and resuming
from your own code.

## Point your file tools at the workspace

Each stage has a workspace folder: the web app's file browser shows it, and the
built-in agents read and write files there. Your own tools should use it too, rather
than the current directory:

<!-- snippet: check -->
```python
from langchain_core.tools import tool
from langstage_core import Workspace, workspace_root


@tool
def save_note(name: str, text: str) -> str:
    """Save a note in the workspace."""
    path = Workspace(workspace_root()).subpath("notes", f"{name}.md")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return f"saved notes/{name}.md"
```

`subpath` refuses a name such as `../../etc/passwd` that would leave the folder.
Choose the folder with `LANGSTAGE_WORKSPACE_ROOT=data`, with `[workspace] root = "data"`
in `langstage.toml` (web app, terminal and JupyterLab), or with
`langstage run --workspace data`. The stage sets it before it imports your agent, so
`workspace_root()` is already right at import time, for a backend you build once,
such as deepagents' `FilesystemBackend(root_dir=workspace_root())`. See
[Configuration](../getting-started/configuration.md#relative-paths-resolve-against-the-file-theyre-in)
for how relative paths resolve.

## Use tools from an MCP server

Load the server's tools with LangChain's MCP adapters and pass them to your agent like any
other tools. Install them with version 1 of the MCP SDK, which this recipe uses:
`pip install langchain-mcp-adapters "mcp<2"`. Codraft needs version 2, so this recipe
doesn't work in the same environment as `langstage-codraft` yet.

<!-- snippet: skip -->
```python
import asyncio
import sys

from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient(
    {
        "orders": {
            "command": sys.executable,
            "args": ["orders_server.py"],
            "transport": "stdio",
        },
    }
)
tools = asyncio.run(client.get_tools())

graph = create_agent("anthropic:claude-sonnet-5", tools=tools)
```

Here `orders_server.py` is a small server written with the MCP SDK:

<!-- snippet: skip -->
```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("orders")


@mcp.tool()
def order_status(order_id: str) -> str:
    """Look up an Acme order's status."""
    return f"Order {order_id}: shipped"


if __name__ == "__main__":
    mcp.run()
```

Any MCP server works the same way. For a published one, set `"command"` and `"args"`
to the command its README gives (for example `npx` and the package name), or use
`"transport": "streamable_http"` with a `"url"` for a remote server. The tools are
listed once, when a stage loads the agent. Each call starts the stdio server again,
so run the stage from the folder the relative `args` path assumes. Tool calls show in
every stage like any other tool, and
[Ask before a tool runs](#ask-before-a-tool-runs) works with them by name.

## Run a prompt on a schedule

Pick the one that matches where the agent lives:

- **Web app:** the **Schedules** tab runs a prompt on a cron expression and puts each
  run on the task board. Cron times are UTC.
  [Details](../stages/web.md#schedules).
- **Hermes:** `langstage-hermes cron create --prompt "…" --schedule "0 18 * * MON-FRI"`,
  then run `langstage-hermes cron daemon`.
  [Details](../stages/hermes.md#scheduled-runs-cron).
- **Any agent, from your OS scheduler:** run one turn with `langstage-cli` and keep
  the reply:

<!-- snippet: skip -->
```bash
# crontab: weekdays at 09:00
0 9 * * 1-5  cd /srv/agent && langstage-cli -a agent.py "Summarize yesterday's tickets" >> digest.log 2>> errors.log
```

The reply goes to stdout and errors go to stderr. The exit code tells you what
happened: `0` replied, `1` failed, `2` paused on an approval nobody can answer. A
scheduled run has no one to answer, so either keep approval-gated tools out of it or
pass `--no-interactive`, which approves every pending action automatically.
[Exit codes](../reference/exit-codes.md) lists them for every command.

## Serve the web app behind a reverse proxy

The web app answers only to local host names by default. Behind a proxy that
forwards the public host name (Caddy and Traefik do), allow that name:

<!-- snippet: check -->
```toml
[server]
allowed_hosts = ["agent.example.com"]
```

or `LANGSTAGE_ALLOWED_HOSTS=agent.example.com`. nginx's plain `proxy_pass` sends
`127.0.0.1:<port>` and needs nothing. Add a password with `--auth-password` before
you expose it, and see [Web: Host names](../stages/web.md#host-names) and
[CORS](../stages/web.md#cors). Codraft has its own proxy settings for serving under
a path prefix: see [Documents](../stages/codraft.md).

## Serve your agent to your own frontend

`langstage-agui` serves any LangGraph agent over the AG-UI protocol, so a CopilotKit
or other AG-UI client can talk to it:

<!-- snippet: check -->
```bash
langstage-agui -a agent.py:graph --port 8123
```

[Serve over AG-UI](../reference/agui-server.md) covers the endpoints, CORS and the
event stream.

## Trace runs in LangSmith

Every stage runs your graph with LangChain's own callbacks, so LangSmith's standard
environment variables turn tracing on. Nothing in your agent or LangStage changes:

<!-- snippet: check -->
```bash
export LANGSMITH_TRACING=true
export LANGSMITH_API_KEY=...
export LANGSMITH_PROJECT=acme-support      # optional
langstage-cli -a agent.py "Where is order A-1?"
```

Each run carries the conversation's `thread_id` in its metadata, which is what
LangSmith's Threads view groups by, so a multi-turn chat shows up as one thread.
[LangStage vs LangSmith](../comparison.md) covers what each is for.

## Read a setting from `langstage.toml` in your agent

Put your agent's own settings in a `[configurable]` table. The stage passes it to
your graph as `config["configurable"]` on every turn, so you can change a value
without editing the agent:

<!-- snippet: check -->
```toml
[configurable]
refund_limit = 250
currency = "EUR"
```

A tool reads it from the `RunnableConfig` that LangChain passes to any tool that asks
for one. The model never sees that argument:

<!-- snippet: run -->
```python
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool


@tool
def refund_limit(config: RunnableConfig) -> str:
    """The largest refund the agent may approve on its own."""
    settings = config.get("configurable", {})
    return f"{settings.get('currency', 'USD')} {settings.get('refund_limit', 0)}"


# What a turn does with the table above:
print(refund_limit.invoke({}, config={"configurable": {"refund_limit": 250, "currency": "EUR"}}))
```

The terminal, the VS Code sidecar and `langstage-agui` (serving and `-m`) forward
the table; `--show-config` lists it. See
[Configuration](../getting-started/configuration.md#configurable).

## Keep data per conversation

Each conversation has its own `thread_id` in `config["configurable"]`. It stays the
same when you continue a conversation (for example `langstage-cli -c` or
`--resume <id>`) and is new for a new one. Key per-conversation data by it:

<!-- snippet: run -->
```python
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langstage_core import Workspace, workspace_root


@tool
def remember(fact: str, config: RunnableConfig) -> str:
    """Write down a fact about this conversation for later turns."""
    thread = config["configurable"]["thread_id"]
    path = Workspace(workspace_root()).subpath(".notes", f"{thread}.md")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(f"- {fact}\n")
    return f"noted ({path.name})"


print(remember.invoke({"fact": "Northwind's order A-1 ships Friday"},
                      config={"configurable": {"thread_id": "t-1"}}))
```

For memory that the model reads back every turn, keep it in the graph's state
instead: the checkpointer already stores that per `thread_id`. A file is for data
you want to open, share or keep after the conversation is deleted.

## Cap the model and tool calls in a turn

A model that keeps calling tools can run up cost before you notice. LangChain's
limit middleware ends the loop for you, and it's part of your agent, so every stage
honors it:

<!-- snippet: run -->
```python
from itertools import count

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from langchain_core.tools import tool


@tool
def search_orders(query: str) -> str:
    """Search Acme's order system."""
    return "no match"


class StubbornModel(GenericFakeChatModel):
    """A stand-in model that never stops searching. Use your real model here."""

    def bind_tools(self, tools, **kw):
        return self


model = StubbornModel(messages=(
    AIMessage(content="", tool_calls=[{"name": "search_orders", "args": {"query": f"A-{i}"}, "id": f"c{i}"}])
    for i in count()
))

graph = create_agent(
    model,
    tools=[search_orders],
    middleware=[
        ModelCallLimitMiddleware(run_limit=10),                           # model calls per turn
        ToolCallLimitMiddleware(tool_name="search_orders", run_limit=3),  # this tool, per turn
    ],
)

result = graph.invoke({"messages": [{"role": "user", "content": "Find Northwind's order"}]})
print(result["messages"][-1].content)  # Model call limits exceeded: run limit (10/10)
```

A turn is one message from the user. Past the tool's limit, the model is told to stop
calling that tool. Past the model limit, the turn ends with the message above
(`exit_behavior="error"` raises instead). `thread_limit=` counts across the whole
conversation; the stages' checkpointer keeps that count. Leave out `tool_name` to
count every tool.

## Show progress from a long tool

A tool that runs for a minute looks stuck. Have it say what it is doing with LangGraph's
own `get_stream_writer()`, from a tool or a node. This agent is keyless, so you can try it:

<!-- snippet: run file=progress_agent.py -->
```python
import time

from langchain_core.messages import AIMessage
from langgraph.config import get_stream_writer
from langgraph.graph import START, MessagesState, StateGraph

def check_packages(state: MessagesState):
    report = get_stream_writer()
    for i in range(1, 6):
        report({"progress": f"checked {i}/5 packages"})
        time.sleep(1)                                    # the slow part
    return {"messages": [AIMessage("All 5 packages are up to date.")]}

builder = StateGraph(MessagesState)
builder.add_node("check", check_packages)
builder.add_edge(START, "check")
graph = builder.compile()
```

<!-- snippet: run -->
```bash
langstage-cli -a progress_agent.py:graph "check my packages"
```

The terminal shows `checked 3/5 packages... 2s` on the spinner's line, the web app and VS
Code show it where they say the agent is working, and JupyterLab under the typing dots.
Each update replaces the one before, and none are saved. Piped output is the reply alone.

Send a string, or a dict with a `progress`, `text`, `message` or `status` string; anything
else shows as JSON. `dispatch_custom_event` from `langchain_core.callbacks` works too. In
your own code, the updates are the [`progress` frame](../reference/frames.md). Hermes and
Documents don't show them yet.

## Hide a helper model call from the reply

If your graph uses a model to route, classify or write a query, that text would stream as
part of the answer. Tag the call with LangGraph's `nostream`:

<!-- snippet: skip -->
```python
router = model.with_config(tags=["nostream"])      # its output stays out of the reply
```

The web, terminal, JupyterLab and VS Code stages honor it with langstage-core 1.1.1 or later.

## Give Hermes your team's runbooks

Put long-form notes (runbooks, conventions, project background) in Markdown files
under `<HERMES_HOME>/memories/notes/` (`~/.langstage-hermes` unless `HERMES_HOME` is set), and
turn on the notes provider in `langstage-hermes.toml`:

<!-- snippet: check -->
```toml
[memory]
provider = "markdown"
```

The agent then has a `memory_recall` tool and searches the notes when a question
calls for them, returning the matching sections with their file names. Preview what
a question would find, offline and keyless:

<!-- snippet: check -->
```bash
langstage-hermes memory notes "roll back a deploy"
```

Unlike `MEMORY.md`, the notes aren't added to every prompt, so they can be long. See
[Hermes](../stages/hermes.md#look-inside-offline).
