---
title: Run a LangGraph agent in the terminal
description: Chat with any LangGraph agent from the command line, with streaming, tool calls, approvals and sessions you can pick up later.
---

# Terminal — `langstage-cli`

The terminal stage: a Claude Code-style CLI that runs *any* LangGraph
`CompiledGraph` from the command line, with streaming, tool-call rendering,
human-in-the-loop approval, and sessions you can pick up later. It runs *your*
agent; it isn't a bundled coding agent.

[:material-github: dkedar7/langstage-cli](https://github.com/dkedar7/langstage-cli){ .md-button }
[:material-package: PyPI](https://pypi.org/project/langstage-cli/){ .md-button }

## Quickstart

<!-- snippet: run server needs=prompt.md -->
```bash
pip install langstage-cli

langstage-cli --demo "hello"                                   # keyless echo agent
langstage-cli -a langstage_core.demo.tools:graph "use a tool"  # keyless tools / reasoning / HITL demo
langstage-cli init                                             # scaffold my_agent.py + langstage.toml
langstage-cli "hi"                                             # runs the scaffolded agent, no -a needed
langstage-cli -a my_agent.py:graph                             # your agent, interactive
langstage-cli -a my_agent.py:graph "What can you do?"          # one message, then exit
langstage-cli -f ./prompt.md                                   # read the message from a file
```

`init` writes a minimal agent that needs only `langgraph` (already installed) and a
`langstage.toml` pointing at it. It won't overwrite either file unless you pass
`--force`.

<figure markdown="span">
  ![langstage-cli in a terminal](../assets/screenshots/cli.png){ width="720" }
</figure>

!!! tip "If something goes wrong"
    [Troubleshooting](../getting-started/troubleshooting.md) covers [no agent specified](../getting-started/troubleshooting.md#no-agent-specified), [a missing API key](../getting-started/troubleshooting.md#no-api-key-it-may-say-connection-error), [a terminal that shows `…`](../getting-started/troubleshooting.md#the-terminal-shows-and-doesnt-answer), [exit code 2](../getting-started/troubleshooting.md#a-run-exits-with-code-2), and more.

## Demo

=== "Interactive: langstage-cli"

    <figure markdown="span">
      ![Animated demo: langstage-cli streams a tool call and a reasoning reply, then shows the approval menu and resumes](../assets/demos/cli.gif){ width="760" loading="lazy" }
      <figcaption><code>langstage-cli -a langstage_core.demo.tools:graph</code>: a tool call, reasoning, and the approval menu. No API key.</figcaption>
    </figure>

=== "One-shot: langstage-agui"

    <figure markdown="span">
      ![Animated demo: langstage-agui --verify, a one-shot -m turn, its --json result, and a paused turn exiting 2](../assets/demos/agui.gif){ width="760" loading="lazy" }
      <figcaption>The core's <code>langstage-agui --demo=tools</code>: <code>--verify</code>, <code>-m</code>, <code>--json</code>, and exit code 2 on a human-in-the-loop pause.</figcaption>
    </figure>

To see the terminal with a real agent on a real model, the Gallery's
[incident investigator](../gallery/incident-investigator.md) searches logs, finds a
bad deploy and asks in the approval menu before it changes production config.

## Options

| Flag | Purpose |
|---|---|
| `-a`, `--agent SPEC` | Agent spec (`path/to/file.py:graph` or `module:graph`). |
| `-g`, `--graph-name NAME` | Graph variable name when the spec has no `:name` (default `graph`). |
| `--demo` | Run the built-in keyless echo agent. |
| `-f`, `--file PATH` | Read the message from a file. |
| `-q`, `--quiet` | Print only the reply (automatic when stdout is piped). |
| `--interactive/--no-interactive` | Ask before approving an interrupt (default), or auto-approve. |
| `-v`, `--verbose` | Show node names, a line for each [progress update](../guides/recipes.md#show-progress-from-a-long-tool), and the full traceback when a load or a turn fails. |
| `-c`, `--continue` | Resume the most recent session for this workspace. |
| `--resume [ID]` | Resume a specific session; bare `--resume` lists them. |
| `--list-sessions` | List resumable sessions and exit. |
| `--persist/--no-persist` | Save this session so it can be resumed (default on). |
| `--verify` | Run one real turn and exit `0` if it completed, non-zero otherwise. |
| `--show-config` | Print the resolved configuration and exit. |
| `--version` | Print the version. |
| `init [--force]` | Scaffold `my_agent.py` and `langstage.toml`. |

A spec's inline `:name` (`app.py:prod`) wins over `-g` / `[agent] graph_name`.
`--show-config` reports the graph that actually runs.

## Interactive commands

In the interactive loop:

| Command | What it does |
|---|---|
| `/help` (`/h`, `/?`) | Help, or `/help <command>` |
| `/status` (`/s`) | Agent, thread, verbose mode, working directory |
| `/version` (`/v`) | Version and the current agent |
| `/config` (`/cfg`) | Show the resolved config, or set a runtime key: `/config [key] [value]` |
| `/verbose [on/off]` | Toggle or set verbose output |
| `/history [N]` (`/hist`) | Recent conversation messages |
| `/clear` (`/c`) | Clear the history and start a fresh thread |
| `/reset` (`/restart`) | Reset the session (history and thread) |
| `/quit` (`/q`, `/exit`) | Exit |

**Tab** completes commands.

**Ctrl+C** stops the running turn and returns to the prompt with the conversation intact
(since 0.6.74; before, it quit the CLI). Your message stays in the conversation, and a
tool call that was cut short is recorded as cancelled. At the prompt, press it twice to
exit. A plain (`def`) tool that is already running can't be interrupted: it finishes in
the background and its result is ignored, so give a slow tool an `async def` if you want
to be able to stop it.

**Multi-line messages** (since 0.6.66). A pasted question with a traceback or a code
snippet is sent as one message, with its line breaks and indentation, and no line in
it runs as a command, so a pasted `/reset` is just text. To type several lines, open a
block with `"""` and close it with a line ending in `"""`:

<!-- snippet: skip -->
```text
❯ """
… Explain this function:
…     def f(x): return x * 2
… """
```

A paste is recognized because its lines arrive together, so lines you type ahead while
a turn is running are sent together too. Inside a paste, `"""` is just text: a snippet that
starts with a docstring is sent as-is (since 0.6.68).

In the approval menu, **↑**/**↓** or an option's number moves the highlight, and
**Enter** confirms it. **Esc**, **q**, **Ctrl+D** and **Ctrl+C** leave without deciding:
the CLI exits `2` and the turn stays paused. It says so on stderr and names the
command that picks the turn up again, `langstage-cli -c` (or `--resume <id>`), with
`-a <spec>` added when you named the agent with `-a` (since 0.6.69); see
[Sessions](#sessions).

In Git Bash / mintty, which can't drive the arrow-key menu, the same options are
numbered and you type a number or the start of an option's name (`a`, `r`), then
**Enter** (since 0.6.61). **Enter** alone picks option 1, and `q`, **Ctrl+C** or end
of input leave the turn paused with exit `2`.

## Sessions

Every run saves its conversation, so a later run can continue it, the way Claude
Code or Aider do. You don't need a checkpointer in your graph.

<!-- snippet: check -->
```bash
langstage-cli --demo "remember: my name is Kedar"   # a new session, saved
langstage-cli --demo -c "what's my name?"           # continue this agent's most recent session
langstage-cli --list-sessions                       # sessions for this workspace
langstage-cli --resume 3f2a                         # a specific one (an unambiguous prefix works)
```

- Each session records the agent that made it, and `--list-sessions` shows it. `-c`
  continues the most recent session **for the current agent**, so switching from
  `--demo` to your own graph doesn't hand it the demo's conversation. If the workspace
  only has other agents' sessions, `-c` starts a new one and says so. `--resume <id>`
  with a different agent runs with a note naming both, but a session paused at an
  approval is refused with exit 1 and the command that resumes it with its own agent.
  Sessions saved before 0.6.59 have no recorded agent and still count for `-c`.
- With no agent configured (no `-a`, `LANGSTAGE_AGENT_SPEC` or `langstage.toml`
  spec), `--resume <id>` and `-c` use the agent the session was recorded with and say
  so (since 0.6.64). So `langstage-cli --resume 3f2a` works as `--list-sessions`
  prints it, even for a session started with `-a` or `--demo`.
- Sessions are stored per workspace in `~/.langstage/sessions/<workspace-hash>.sqlite`
  (under `LANGSTAGE_CONFIG_HOME` if set; `LANGSTAGE_CLI_SESSIONS_DIR` moves them).
- Turn persistence off with `--no-persist`, `LANGSTAGE_PERSIST=0`, or
  `[session] persist = false` in `langstage.toml`.
- `--no-persist -c` resumes **read-only**: the run sees the earlier conversation but
  saves nothing.
- A graph that compiles in its **own** checkpointer keeps it, and the CLI's store
  isn't used. `/config`, `/status` and `--list-sessions` say so. An in-memory
  `MemorySaver` gets a note on stderr, since nothing it holds survives the run.
- `/clear` and `/reset` start a new thread, which becomes its own session.

## Scripting

A single-shot run (a `MESSAGE` argument, `-f`, or piped stdin) prints only the
agent's reply when stdout is piped: no header, spinner, tool chatter, timing or
color. Errors and diagnostics go to stderr, as does anything your agent `print`s
while it is imported. The exit code tells you whether the turn worked
(see [Exit codes](../reference/exit-codes.md)). To turn color off in a terminal too,
set [`NO_COLOR`](https://no-color.org) to any non-empty value; the layout stays.

<!-- snippet: run needs=prompt.txt -->
```bash
answer=$(langstage-cli --demo "say hi") || echo "run failed" >&2
echo "$answer"                        # (demo agent) You said: say hi

cat prompt.txt | langstage-cli --demo # all of stdin is ONE message

# Since 0.6.76: the piped text, a blank line, then your message
cat prompt.txt | langstage-cli --demo -f - "Summarize this"
```

- Piped stdin is sent as a single message, like `-f`. Lines starting with `/` are
  part of the message, not commands.
- An empty `MESSAGE` or empty stdin is an error, not a silent no-op.
- When a turn ends on a tool result with no assistant text after it (a
  `return_direct` tool), that result is the reply. A turn that leaves nothing to
  print exits `1` with a note on stderr.
- A terminal still gets the interactive REPL (on Windows, that includes mintty /
  Git Bash).
- `-q` forces the same clean output in a terminal.
- An interrupt needs a person: with stdin not a terminal, the CLI stops rather
  than approve blind, and exits `2` ("paused"). `--no-interactive` auto-approves on
  purpose.

Gate CI on an agent with `--verify`:

<!-- snippet: run needs=my_agent.py -->
```bash
langstage-cli --verify -a my_agent.py:graph || { echo "agent broken" >&2; exit 1; }
```

## Rendering

- **Markdown.** Replies render bold, italics, inline code, links, and fenced code
  blocks. A link keeps its URL: `[the docs](https://example.org/docs)` shows as an
  underlined `the docs (https://example.org/docs)`, and as plain text under `NO_COLOR`
  (since 0.6.65). Styling is applied per line as the reply streams, so a `**bold**` span
  split across tokens still renders, and code spans and `* bullets` are left alone.
- **Messages and tools.** Each assistant message starts its own block, a message's
  text prints before its own tool calls, and tool results never run into an open
  line of text.
- **Approvals** list every argument of the action as `name=value`, with control
  characters escaped so a tool argument can't fake prompt text. A `description` you
  set in `HumanInTheLoopMiddleware(interrupt_on=...)` shows in full under the tool
  name, line breaks kept (since 0.6.62); the middleware's default one, which only
  repeats the arguments, is left out. See
  [Human-in-the-loop](../guides/human-in-the-loop.md).
- **Graphs without `messages`.** A graph whose state has no `messages` channel
  (say `{"query", "answer"}`) still runs: the CLI prints its final state as JSON,
  with a note on stderr. A turn with nothing to show is an error.

## Configuration

`langstage-cli` reads the global `~/.langstage/config.toml` and the nearest project
`langstage.toml`, then `LANGSTAGE_*` env vars, then flags. See
[Configuration](../getting-started/configuration.md).

<!-- snippet: check -->
```toml title="langstage.toml"
[agent]
spec = "my_agent.py:graph"   # relative to this file

[workspace]
root = "."

[ui]
verbose = true

[session]
persist = true

[configurable]               # seeds RunnableConfig["configurable"]
thread_id = "my-thread"      # a pinned thread persists across runs
```

## Programmatic use

The CLI streams through the core's chunk wire. To do the same in your own code:

<!-- snippet: run -->
```python
import asyncio
from langstage_core import load_agent_spec
from langstage_core.agui import build_agent, iter_chunk_frames

agent = build_agent(load_agent_spec("langstage_core.demo.stub:graph"))   # or "my_agent.py:graph"

async def main():
    async for chunk in iter_chunk_frames(agent, "Hello!", thread_id="s1"):
        if chunk.get("chunk"):
            print(chunk["chunk"], end="")
    print()

asyncio.run(main())
```

A `streaming` chunk carries exactly one payload key (`chunk`, `reasoning`,
`tool_calls`, `tool_result` or `extraction`). See the
[frame reference](../reference/frames.md).
